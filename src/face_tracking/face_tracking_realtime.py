import cv2
import numpy as np
import supervision as sv
from ultralytics import YOLO
import torch

# Kategorileri bu sözlükte tutabilirsiniz
category_dict = {
    0: 'Face'
}

def face_tracking_realtime(
    model_path: str = "best.pt",
    conf_threshold: float = 0.3,
    alpha: float = 0.8  # smoothing faktörü
):
    """
    Webcam'den gelen görüntüde yüz tespiti. 
    Ufak hareketlerde bounding box'ın titremesini azaltmak için
    basit bir smoothing uygulanır.
    'q' ile çıkış yapabilirsiniz.
    """
    print(f"[INFO] Loading YOLO model from: {model_path}")
    torch.cuda.empty_cache()

    model = YOLO(model_path)
    model.to("cuda").half()  # varsa GPU kullanımı
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # Önceki bounding box değerlerini saklamak için (x1, y1, x2, y2)
    prev_box = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # YOLO tahmini
        results = model.predict(source=frame, device='cpu')[0]
        detections = sv.Detections.from_ultralytics(results)

        # En yüksek confident yüzü bulalım (veya direkt en büyük alan)
        max_area = 0
        best_box = None
        best_conf = 0
        best_class_id = None

        for xyxy, class_id, confidence in zip(
            detections.xyxy, detections.class_id, detections.confidence
        ):
            x1, y1, x2, y2 = xyxy
            if confidence < conf_threshold:
                continue
            area = (x2 - x1) * (y2 - y1)
            if area > max_area:
                max_area = area
                best_box = (x1, y1, x2, y2)
                best_conf = confidence
                best_class_id = class_id

        # Sadece 1 kutu çizeceksek (tek yüz varsayımı)
        if best_box is not None:
            if prev_box is None:
                # İlk kutu anlık olarak gelsin
                prev_box = best_box
            else:
                # Smoothing: x(t) = alpha*x(t-1) + (1-alpha)*x(t)
                # Burada her koordinatı ayrı ayrı harmanlıyoruz
                x1_p, y1_p, x2_p, y2_p = prev_box
                x1_c, y1_c, x2_c, y2_c = best_box

                x1_s = alpha * x1_p + (1 - alpha) * x1_c
                y1_s = alpha * y1_p + (1 - alpha) * y1_c
                x2_s = alpha * x2_p + (1 - alpha) * x2_c
                y2_s = alpha * y2_p + (1 - alpha) * y2_c

                prev_box = (x1_s, y1_s, x2_s, y2_s)  # yeni kutumuz

            x1_d, y1_d, x2_d, y2_d = prev_box
            class_name = category_dict.get(best_class_id, f"cls_{best_class_id}")
            cv2.rectangle(
                frame,
                (int(x1_d), int(y1_d)),
                (int(x2_d), int(y2_d)),
                (255, 0, 0), 2
            )
            cv2.putText(
                frame,
                f"{class_name}: {best_conf:.2f}",
                (int(x1_d), int(y1_d) - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (255, 0, 0),
                2
            )
        else:
            # Hiç yüz yoksa kutu sıfırlayalım
            prev_box = None

        cv2.imshow("Webcam - Press Q to exit", frame)
        if cv2.waitKey(25) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
