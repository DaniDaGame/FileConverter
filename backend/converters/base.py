import os
from abc import ABC, abstractmethod

class BaseConverter(ABC):
    @abstractmethod
    def convert(self, input_path: str, output_path: str, **kwargs) -> str:
        """
        Convert the file from input_path to output_path.
        Returns the path to the converted file.
        """
        pass

    def validate_file(self, file_path: str) -> bool:
        return os.path.exists(file_path)
