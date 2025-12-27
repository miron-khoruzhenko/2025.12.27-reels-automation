import os
from pydub import AudioSegment
from utils.logger import setup_logger

def video_to_audio(video_path: str, output_audio_path: str, audio_format: str = "wav") -> None:
    """
    Videodan sesi ayırarak ayrı bir ses dosyası oluşturur (ör. WAV).
    
    :param video_path: Giriş video dosyasının yolu
    :param output_audio_path: Çıktı ses dosyasının yolu
    :param audio_format: 'wav', 'mp3' vb.
    """
    logger = setup_logger()
    
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Video dosyası bulunamadı: {video_path}")

    logger.info(f"\nVideodan ses ayrıştırılıyor: {video_path}")

    audio = AudioSegment.from_file(video_path)
    audio.export(output_audio_path, format=audio_format)

    logger.info(f"[OK] Ses dosyası oluşturuldu: {output_audio_path}")
