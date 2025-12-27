from datetime import datetime
import os 

from templates.template_1 import create_template_1_video

from src.face_tracking.face_tracking_and_crop import FaceTrackingCropper
from src.video_proccess.video_to_audio import video_to_audio
from src.video_proccess.parse_subtitles import parse_and_split_subtitles
from src.video_proccess.audio_to_text import audio_to_text 
from utils.decorators.get_script_time import time_it, logger_class

import json
from utils.logger import setup_logger

class VideoProcessor:
    def __init__(self, config_path):
        self.dir_path = os.path.dirname(os.path.realpath(__file__))

        with open(config_path, 'r') as f:
            self.config : dict = json.load(f)

        self._update_paths()
        self.logger = setup_logger()

    def _update_paths(self):
        """
        Преобразует относительные пути в конфигурации в абсолютные.
        """
        for key, value in self.config.items():
            if isinstance(value, str) and value.startswith(("assets/", "dist/", "weights/", "final/")):
                self.config[key] = os.path.join(self.dir_path, value)

    def process_video(self):
        self.face_tracking_and_crop()
        self.create_subtitles()
        self.create_final_video()
        logger_class.display_logs()
        

    @time_it
    def face_tracking_and_crop(self):
        self.face_tracker = FaceTrackingCropper(
            # model_path=self.config["yolo_model_path_large"],
            model_path=self.config["yolo_model_path_nano_255"],
            conf_threshold=self.config["conf_threshold"],
            desired_ratio=self.config["desired_ratio"]
        )
        self.face_tracker.process_video(
            input_video=self.config["video_input_path"],
            output_video=self.config["vertical_video_path"]
        )

    @time_it
    def create_subtitles(self):
        start_time = datetime.now()
        video_to_audio(
            self.config["vertical_video_path"], 
            self.config["audio_wav_path"], "wav"
        )
        audio_to_text(
            self.config["audio_wav_path"], 
            self.config["subtitle_json_path"]
        )
        self.logger.info(f'Audio to text done in: {datetime.now() - start_time}')

        start_time = datetime.now()
        parse_and_split_subtitles(
            self.config["subtitle_json_path"], 
            self.config["fixed_subtitle_json_path"], 
            self.config["split_duration"]
        )
        self.logger.info(f'Parse and split subtitles done in: {datetime.now() - start_time}')

    @time_it
    def create_final_video(self):
        create_template_1_video(
            video_path=self.config["vertical_video_path"],
            audio_path=self.config["audio_wav_path"],
            subtitle_json_path=self.config["fixed_subtitle_json_path"],
            background_image_path=self.config["background_img_path"],
            output_path=self.config["final_output_path"],
            font_path=self.config["font_path"],
        )



if __name__ == "__main__":
    processor = VideoProcessor("./assets/config/config.json")
    processor.process_video()