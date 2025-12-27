from moviepy import VideoFileClip

# Задайте путь к видеофайлу
video_path = "./src/[Jimmy Carr] 10 Minutes Of Jimmy Carr Dealing With HECKLERS ｜ Jimmy Carr.mp4"

# Задайте путь для сохранения аудио
audio_output_path = "./dist/tmp.wav"

# Открываем видеофайл
video_clip = VideoFileClip(video_path, audio=True)

# Извлекаем аудиодорожку
audio = video_clip.audio

# Сохраняем аудио в файл
audio.write_audiofile(audio_output_path)

# Закрываем ресурсы
audio.close()
video_clip.close()

print(f"Аудиодорожка сохранена в {audio_output_path}")
