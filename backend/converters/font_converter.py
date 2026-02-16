import os
from fontTools.ttLib import TTFont
from .base import BaseConverter

class FontConverter(BaseConverter):
    SUPPORTED_FORMATS = {
        '.ttf', '.otf', '.woff', '.woff2', '.eot'
    }

    def convert(self, input_path: str, output_path: str, **kwargs) -> str:
        """
        Converts between font formats using fontTools.
        """
        try:
            # Basic TTF/OTF <-> WOFF/WOFF2 conversion
            font = TTFont(input_path)
            
            # WOFF2 compression requires brotli, which should be installed
            font.flavor = None # Default to standard SFNT (ttf/otf)
            
            target_ext = os.path.splitext(output_path)[1].lower()
            if target_ext == '.woff':
                font.flavor = 'woff'
            elif target_ext == '.woff2':
                font.flavor = 'woff2'
            
            font.save(output_path)
            return output_path
        except Exception as e:
            raise RuntimeError(f"Font conversion failed: {str(e)}")
