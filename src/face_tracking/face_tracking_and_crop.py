import os
import subprocess
import cv2
import supervision as sv
from ultralytics import YOLO
from utils.logger import setup_logger
import logging
from tqdm import tqdm

class FaceTrackingCropper:
    def __init__(
        self,
        model_path="best.pt",
        conf_threshold=0.3,
        desired_ratio=9 / 16,
        margin_ratio=0.2,   # Yatay kırpma genişliğinin %20'si kadar "ölü bölge"
        alpha=0.8           # Yumuşatma faktörü
    ):
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.desired_ratio = desired_ratio
        self.margin_ratio = margin_ratio
        self.alpha = alpha
        self.logger = setup_logger()
        logging.getLogger("ultralytics").setLevel(logging.ERROR)

    def process_video(self, input_video: str, output_video: str):
        """
        1) Detects faces in `input_video` using YOLO (best.pt).
        2) Crops each frame vertically based on the largest bounding box (default 9:16 aspect ratio).
           - Küçük yüz hareketlerinde titreme olmaması için "ölü bölge" + "smoothing" yaklaşımı kullanılır.
        3) Saves the output video with the original audio using FFmpeg.
        """
        if not os.path.isfile(input_video):
            self.logger.error(f"Input video not found: {input_video}")
            raise FileNotFoundError(f"Input video not found: {input_video}")

        self.logger.info(f"Loading YOLO model from: {self.model_path}")
        model = YOLO(self.model_path, verbose=False)

        cap = cv2.VideoCapture(input_video)
        if not cap.isOpened():
            self.logger.error(f"Unable to open video: {input_video}")
            raise RuntimeError(f"Unable to open video: {input_video}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        # Yeni dikey kırpma genişliği (9:16 vb.)
        new_width = int(height * self.desired_ratio)
        if new_width > width:
            self.logger.warning("Desired ratio exceeds video width. Falling back to original width.")
            new_width = width

        # Çıkış dosyası (geçici sessiz versiyon)
        temp_out_path = output_video.replace(".mp4", "_temp_silent.mp4")
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(temp_out_path, fourcc, fps, (new_width, height))

        # İlk çerçeve konumu: videonun ortasından başlayalım
        left = (width - new_width) // 2

        # "Ölü bölge" ve smoothing
        margin = int(self.margin_ratio * new_width)

        with tqdm(total=frame_count, desc="Processing frames", unit="frame") as pbar:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                results = model.predict(source=frame, device='cpu')[0]
                detections = sv.Detections.from_ultralytics(results)

                max_area = 0
                face_box = None

                for xyxy, class_id, confidence in zip(
                    detections.xyxy, detections.class_id, detections.confidence
                ):
                    x1, y1, x2, y2 = xyxy
                    if confidence < self.conf_threshold:
                        continue
                    area = (x2 - x1) * (y2 - y1)
                    if area > max_area:
                        max_area = area
                        face_box = (x1, y1, x2, y2)

                if face_box:
                    x1, y1, x2, y2 = face_box
                    face_center = (x1 + x2) / 2

                    # 1) Öncelikle, yüz "ölü bölge" dışına çıktı mı kontrol et
                    #    Yani, "left + margin" ile "left + new_width - margin" arası güvenli alan
                    if face_center < left + margin:
                        # Soldaki margin dışına taştı, soldan kaydır
                        new_left = face_center - margin
                    elif face_center > (left + new_width - margin):
                        # Sağdaki margin dışına taştı, sağdan kaydır
                        new_left = face_center - (new_width - margin)
                    else:
                        # Yüz güvenli bölgede => left sabit kalsın
                        new_left = left

                    # 2) Biraz smoothing ekleyelim ki keskin atlamasın
                    # alpha yüksek ise hareketler yavaşlar, düşükse çabuk takip eder
                    left = int(self.alpha * left + (1 - self.alpha) * new_left)

                # Sınırları kontrol
                if left < 0:
                    left = 0
                if left + new_width > width:
                    left = width - new_width

                crop_frame = frame[:, left:left + new_width]
                out.write(crop_frame)
                pbar.update(1)

        cap.release()
        out.release()

        # Orijinal sesi ekle
        cmd = [
            "ffmpeg", "-y",
            "-i", temp_out_path,
            "-i", input_video,
            "-c:v", "copy",
            "-c:a", "aac",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-shortest",
            output_video
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        if os.path.exists(temp_out_path):
            os.remove(temp_out_path)

        self.logger.info(f"Final vertical video created: {output_video}")
