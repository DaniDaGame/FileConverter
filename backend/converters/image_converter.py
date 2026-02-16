import os
from PIL import Image
from pillow_heif import register_heif_opener
from .base import BaseConverter

# Register HEIF opener for HEIC support
register_heif_opener()

class ImageConverter(BaseConverter):
    SUPPORTED_FORMATS = {
        '.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tiff', '.tif', 
        '.ico', '.icns', '.heic', '.heif', '.avif', '.ppm', '.sgi', '.spi', 
        '.tga', '.psd'
    }

    def convert(self, input_path: str, output_path: str, **kwargs) -> str:
        """
        Converts image files.
        """
        try:
            with Image.open(input_path) as img:
                # Handle RGBA/P/CMYK to RGB conversion for formats like JPEG that don't support alpha
                # Also handle PSDs which might be CMYK
                if output_path.lower().endswith(('.jpg', '.jpeg')) or img.mode == 'CMYK':
                     if img.mode in ('RGBA', 'P', 'CMYK'):
                        img = img.convert('RGB')
                
                # Fix for "unsupported operand type(s) for &: 'bytes' and 'int'" 
                # This often happens with pillow-heif handling exif/info
                # We strip info/exif by creating a new image from data if possible
                
                # Force loading
                img.load()
                
                # Create a clean copy to strip problematic metadata if needed
                # Ideally we just save, but if that fails we try this
                try:
                    img.save(output_path)
                except (TypeError, ValueError, OSError) as e:
                     # "unsupported operand type..." is a TypeError. 
                     # Fallback: create a new image properly
                     clean_img = Image.new(img.mode, img.size)
                     clean_img.putdata(list(img.getdata()))
                     clean_img.save(output_path)

                return output_path
        except Exception as e:
            # Check if it's the specific byte/int error and try one last ditch effort
            if "bytes' and 'int'" in str(e):
                 try:
                     with Image.open(input_path) as img:
                         img = img.convert("RGB")
                         data = img.getdata()
                         clean_img = Image.new("RGB", img.size)
                         clean_img.putdata(data)
                         clean_img.save(output_path)
                         return output_path
                 except Exception as final_e:
                     raise RuntimeError(f"Image conversion failed (retry): {str(final_e)}")

            raise RuntimeError(f"Image conversion failed: {str(e)}")
