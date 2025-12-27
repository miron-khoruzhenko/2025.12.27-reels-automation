import json
import os
from utils.logger import setup_logger

def parse_and_split_subtitles(
    input_json_path: str, 
    output_json_path: str, 
    max_chars: int = 40
):
    """
    main.json dosyasındaki segmentleri okur, 
    uzun 'text' kısımlarını max_chars eşiğine göre 
    alt segmentlere böler ve dist/subtitles/ klasörüne 
    main_fixed.json dosyasını kaydeder.

    :param input_json_path: Giriş JSON dosyası (örn. dist/subtitles/main.json)
    :param output_json_path: Çıkış JSON dosyası (örn. dist/subtitles/main_fixed.json)
    :param max_chars: Bir seferde görüntülenebilecek metnin maksimum karakter sayısı
    """
    logger = setup_logger()
    
    if not os.path.isfile(input_json_path):
        raise FileNotFoundError(f"Girdi JSON dosyası bulunamadı: {input_json_path}")

    # 1. Mevcut altyazı dosyasını JSON olarak yükle
    with open(input_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    segments = data.get("segments", [])
    new_segments = []

    # 2. Her segmenti kontrol et
    for seg in segments:
        start_time = float(seg["start"])
        end_time = float(seg["end"])
        text = seg["text"]

        duration = end_time - start_time

        # Metin uzunluğu 'max_chars' altındaysa, doğrudan ekle
        if len(text) <= max_chars:
            # logger.info(f'No formattion text: {text} - {len(text)}')
            new_segments.append({
                "start": start_time,
                "end": end_time,
                "text": text
            })
        else:
            # logger.info(f'Formattion text: {text} - {len(text)}')
            # Metni belli parçalara ayır
            chunks = [
                text[i : i + max_chars] 
                for i in range(0, len(text), max_chars)
            ]
            num_chunks = len(chunks)
            # Her parçaya düşecek süre
            chunk_duration = duration / num_chunks if num_chunks > 0 else duration

            current_start = start_time

            for c in chunks:
                current_end = current_start + chunk_duration
                new_segments.append({
                    "start": current_start,
                    "end": current_end,
                    "text": c
                })
                current_start = current_end

    # 3. Yeni segment listesini kaydet
    output_data = {"segments": new_segments}
    with open(output_json_path, "w", encoding="utf-8") as outfile:
        json.dump(output_data, outfile, ensure_ascii=False, indent=4)

    logger.info(f"[OK] Parçalanmış altyazı dosyası kaydedildi: {output_json_path}")
