import cv2
import numpy as np
import json
import os
from tqdm import tqdm
import subprocess

# Добавляем импорт из PIL
from PIL import Image, ImageDraw, ImageFont

from utils.logger import setup_logger

def textsize(text, font):
    im = Image.new(mode="P", size=(0, 0))
    draw = ImageDraw.Draw(im)
    _, _, width, height = draw.textbbox((0, 0), text=text, font=font)
    return width, height

def create_template_1_video(
    video_path: str,
    audio_path: str,
    subtitle_json_path: str,
    background_image_path: str,  # в данном примере можно не использовать, если делаем чисто белый фон
    output_path: str,
    final_width: int = 1080,
    final_height: int = 1920,
    max_text_width_ratio: float = 0.8,
    font_scale: float = 1.0,
    font_thickness: int = 2,
    # Новый параметр: путь к вашему TTF-файлу
    font_path: str = "Montserrat-Regular.ttf",
    # Размер шрифта (можно варьировать, чтобы приблизительно соответствовать нужной высоте текста)
    pil_font_size: int = 48
):
    """
    Пример функции, где используем PIL для отрисовки текста с чёрной обводкой и белым цветом.
    """

    logger = setup_logger()
    logger.info(f"\nTemplate_1 video render started.")

    # Размер фона
    BG_WIDTH, BG_HEIGHT = final_width, final_height

    # Проверка файлов
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Видео файл не найден: {video_path}")
    if not os.path.isfile(subtitle_json_path):
        raise FileNotFoundError(f"Файл субтитров не найден: {subtitle_json_path}")

    # Создание (или загрузка) фонового изображения
    # Если нужен чисто белый фон:
    bg_img = np.full((BG_HEIGHT, BG_WIDTH, 3), 255, dtype=np.uint8)
    
    # Если хотите использовать background_image_path и размыть его, раскомментируйте:
    # if not os.path.isfile(background_image_path):
    #     raise FileNotFoundError(f"Файл фонового изображения не найден: {background_image_path}")
    # bg_img = cv2.imread(background_image_path)
    # bg_img = cv2.resize(bg_img, (BG_WIDTH, BG_HEIGHT))
    # bg_img = cv2.GaussianBlur(bg_img, (25, 25), 0)

    # Открытие входного видео
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    video_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    video_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # Инициализация VideoWriter для результата
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path.replace(".mp4", "_temp.mp4"), fourcc, fps, (BG_WIDTH, BG_HEIGHT))

    # Загрузка субтитров
    with open(subtitle_json_path, "r", encoding="utf-8") as f:
        subtitle_data = json.load(f)
    segments = subtitle_data.get("segments", [])

    # Индексы и счётчики
    frame_index = 0
    subtitle_idx = 0
    total_segments = len(segments)

    # Готовим PIL-шрифт (TrueType)
    # Важно: Укажите корректный путь к файлу .ttf
    # pil_font = ImageFont.truetype(font_path, size=pil_font_size)
    pil_font = ImageFont.truetype(font_path, size=pil_font_size)

    with tqdm(total=frame_count, desc="Processing template", unit="frame") as pbar:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            current_time = frame_index / fps

            # Копируем фон
            composed_frame = bg_img.copy()

            # Рассчитываем размеры входного кадра при "вписывании" в фон
            vid_aspect = video_width / video_height
            bg_aspect = BG_WIDTH / BG_HEIGHT

            if vid_aspect > bg_aspect:
                new_w = BG_WIDTH
                new_h = int(BG_WIDTH / vid_aspect)
            else:
                new_h = BG_HEIGHT
                new_w = int(BG_HEIGHT * vid_aspect)

            resized_frame = cv2.resize(frame, (new_w, new_h))

            # Координаты для центрирования
            x_offset = (BG_WIDTH - new_w) // 2
            y_offset = (BG_HEIGHT - new_h) // 2

            # Помещаем кадр на белый фон
            composed_frame[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized_frame

            # Ищем подходящий сегмент субтитров
            while subtitle_idx < total_segments and segments[subtitle_idx]["end"] < current_time:
                subtitle_idx += 1

            # Если текущий кадр попадает в интервал сегмента — рисуем субтитры
            if subtitle_idx < total_segments:
                seg = segments[subtitle_idx]
                if seg["start"] <= current_time < seg["end"]:
                    text = seg["text"]

                    # Конвертируем OpenCV (BGR) -> PIL (RGB)
                    pil_image = Image.fromarray(cv2.cvtColor(composed_frame, cv2.COLOR_BGR2RGB))

                    # Создаём контекст рисования
                    draw = ImageDraw.Draw(pil_image)

                    # Рассчитываем позицию для текста
                    # Например, рисуем ближе к нижней части
                    x_text_center = BG_WIDTH // 2
                    y_text = BG_HEIGHT - 400

                    # Размер текста (для центрирования)
                    # text_w, text_h = draw.textsize(text, font=pil_font)
                    text_w, text_h = textsize(text, font=pil_font)
                    text_x = x_text_center - text_w // 2

                    # Параметры для текста
                    # fill=(255,255,255) — белый цвет
                    # stroke_width=2, stroke_fill=(0,0,0) — чёрная обводка
                    draw.text(
                        (text_x, y_text),
                        text,
                        font=pil_font,
                        fill=(255, 255, 255),
                        stroke_width=2,
                        stroke_fill=(0, 0, 0)
                    )

                    # Обратно PIL (RGB) -> OpenCV (BGR)
                    composed_frame = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

            # Записываем обработанный кадр в выходное видео
            out.write(composed_frame)
            frame_index += 1
            pbar.update(1)

    # Освобождаем ресурсы
    cap.release()
    out.release()


    cmd = [
        "ffmpeg", "-y",
        "-i", output_path.replace(".mp4", "_temp.mp4"),
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-shortest",
        output_path
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    logger.info(f"[OK] Template_1 video render finished. Result: {output_path}")
