import logging
from datetime import datetime
import os
from pathlib import Path

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s - %(levelname)s - %(message)s",
#     handlers=[
#         logging.FileHandler("process.log"),
#         logging.StreamHandler()
#     ]
# )

# logging.info('Process started')

# def setup_logger(name="app", log_file="app.log", level=logging.INFO):
#     logger = logging.getLogger(name)
#     logger.setLevel(level)

#     console_handler = logging.StreamHandler()
#     file_handler = logging.FileHandler(log_file)

#     formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
#     console_handler.setFormatter(formatter)
#     file_handler.setFormatter(formatter)

#     logger.addHandler(console_handler)
#     logger.addHandler(file_handler)

#     return logger

def setup_logger(name="app", logs_dir="dist/log", level=logging.INFO):
    """
    Настраивает и возвращает общий логгер.

    :param name: Имя логгера.
    :param logs_dir: Директория для хранения лог-файлов.
    :param level: Уровень логирования.
    :return: Настроенный логгер.
    """
    # Определяем корень проекта относительно этого файла
    project_root = Path(__file__).resolve().parents[1]
    # print(project_root)
    logs_path = project_root / logs_dir

    # Создаем папку для логов, если ее нет
    if not logs_path.exists():
        logs_path.mkdir(parents=True)

    # Формируем имя файла с датой и временем
    log_filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_log-file.log")
    # log_filepath = os.path.join(logs_dir, log_filename)
    log_filepath = logs_path / log_filename
    
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    # Создаем папку для логов, если ее нет
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)

    # Создаем логгер
    logger.setLevel(level)

    # Создаем обработчики
    console_handler = logging.StreamHandler()
    file_handler = logging.FileHandler(log_filepath)

    # Настраиваем форматирование
    console_formatter = logging.Formatter("[%(levelname)s](%(asctime)s): %(message)s", "%M:%S")
    file_formatter = logging.Formatter("%(levelname)s - %(asctime)s - %(filename)s - %(message)s")

    console_handler.setFormatter(console_formatter)
    file_handler.setFormatter(file_formatter)

    # Добавляем обработчики
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger