import whisper
import os
import json
from utils.logger import setup_logger

def audio_to_text(audio_path: str, output_json_path: str) -> None:
    """
    Whisper kullanarak ses dosyasından altyazı bilgisini JSON formatında oluşturur.
    
    :param audio_path: Ses dosyasının yolu
    :param output_json_path: Altyazı verisinin JSON olarak kaydedileceği dosya yolu
    """
    logger = setup_logger()
    
    model_ver = 'turbo'
    
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Ses dosyası bulunamadı: {audio_path}")

    logger.info(f"\n Whisper modeli yükleniyor: {model_ver}")
    model = whisper.load_model(model_ver)  # large-v2 modelini yüklüyoruz

    logger.info(f"[INFO] Ses transcribe işlemi başlıyor: {audio_path}")
    result = model.transcribe(audio_path, verbose=False)

    segments = []
    for seg in result["segments"]:
        segments.append({
            "start": seg["start"],
            "end": seg["end"],
            "text": seg["text"]
        })

    # JSON formatında kaydet
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump({"segments": segments}, f, ensure_ascii=False, indent=4)

    logger.info(f"Altyazı JSON dosyası kaydedildi: {output_json_path}")
