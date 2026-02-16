import os
import ffmpeg
from .base import BaseConverter

class AVConverter(BaseConverter):
    SUPPORTED_VIDEO_FORMATS = {
        '.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.webm', '.mpeg', 
        '.mpg', '.m4v', '.3gp', '.3g2', '.ogg', '.ogv'
    }
    SUPPORTED_AUDIO_FORMATS = {
        '.mp3', '.wav', '.aac', '.flac', '.m4a', '.wma', '.ogg', '.opus', 
        '.aiff', '.alac'
    }

    def convert(self, input_path: str, output_path: str, **kwargs) -> str:
        """
        Converts audio and video files using ffmpeg.
        """
        try:
            stream = ffmpeg.input(input_path)
            
            # Basic conversion
            # For extraction (Video -> Audio), this works automatically if output extension is audio
            stream = ffmpeg.output(stream, output_path, **kwargs)
            
            # Run ffmpeg with overwrite output
            ffmpeg.run(stream, overwrite_output=True, capture_stdout=True, capture_stderr=True)
            
            return output_path
        except ffmpeg.Error as e:
            raise RuntimeError(f"FFmpeg conversion failed: {e.stderr.decode('utf8')}")
        except Exception as e:
            raise RuntimeError(f"AV conversion failed: {str(e)}")
