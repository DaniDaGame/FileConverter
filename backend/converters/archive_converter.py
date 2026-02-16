import os
import patoolib
from .base import BaseConverter

class ArchiveConverter(BaseConverter):
    SUPPORTED_FORMATS = {
        '.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.iso'
    }

    def convert(self, input_path: str, output_path: str, **kwargs) -> str:
        """
        Converts archives (repacking).
        Note: True conversion between archive formats involves extracting and repacking.
        """
        try:
            # Create a temporary directory for extraction
            temp_dir = os.path.join(os.path.dirname(output_path), "_temp_extract_" + os.path.basename(input_path))
            os.makedirs(temp_dir, exist_ok=True)

            # Extract
            patoolib.extract_archive(input_path, outdir=temp_dir)

            # Repack
            patoolib.create_archive(output_path, (temp_dir,))

            # Cleanup
            # In a real app, use shutil.rmtree(temp_dir)
            import shutil
            shutil.rmtree(temp_dir)

            return output_path
        except Exception as e:
            raise RuntimeError(f"Archive conversion failed: {str(e)}")
