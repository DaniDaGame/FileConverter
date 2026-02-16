import os
import uuid
import threading
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys

# Determine if running as a script or frozen exe
if getattr(sys, 'frozen', False):
    bundle_dir = sys._MEIPASS
    # In the spec file, we mapped '../frontend/dist' to 'frontend/dist'
    # and app.py is technically the entry point.
    static_folder_path = os.path.join(bundle_dir, "frontend", "dist")
    
    # Update upload/output paths for frozen app to be next to the executable
    # sys.executable points to the .exe file
    exe_dir = os.path.dirname(sys.executable)
    UPLOAD_FOLDER = os.path.join(exe_dir, 'uploads')
    OUTPUT_FOLDER = os.path.join(exe_dir, 'converted')

    # Add ffmpeg to path if bundled
    # We put it in root of bundle_dir
    os.environ['PATH'] += os.pathsep + bundle_dir
    
else:
    bundle_dir = os.path.dirname(os.path.abspath(__file__))
    static_folder_path = os.path.join(bundle_dir, "../frontend/dist")
    UPLOAD_FOLDER = os.path.join(bundle_dir, 'uploads')
    OUTPUT_FOLDER = os.path.join(bundle_dir, 'converted')

# Ensure backend directory is in sys.path
sys.path.append(bundle_dir)

# Debug logging to a file next to executable
log_path = os.path.join(os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else bundle_dir, 'debug.log')
def log(msg):
    with open(log_path, 'a') as f:
        f.write(str(msg) + '\n')

try:
    log("Starting app...")
    log(f"Bundle dir: {bundle_dir}")
    log(f"Static folder: {static_folder_path}")
    
    from converters.base import BaseConverter
    # We delay import of specific converters until needed to save RAM at startup
    log("Base converter imported")

    app = Flask(__name__, static_folder=static_folder_path, static_url_path="/")
    CORS(app)

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
except Exception as e:
    log(f"Error during init: {e}")
    raise e

def get_converter(ext: str):
    ext = ext.lower()
    
    # Lazy Import Converters
    if ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tiff', '.tif', '.ico', '.icns', '.heic', '.heif', '.avif', '.ppm', '.sgi', '.spi', '.tga', '.psd']:
        from converters.image_converter import ImageConverter
        return ImageConverter()
        
    if ext in ['.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.webm', '.mpeg', '.mpg', '.m4v', '.3gp', '.3g2', '.ogg', '.ogv', '.mp3', '.wav', '.aac', '.flac', '.m4a', '.wma', '.opus', '.aiff', '.alac']:
        from converters.av_converter import AVConverter
        return AVConverter()

    if ext in ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.iso']:
        from converters.archive_converter import ArchiveConverter
        return ArchiveConverter()

    if ext in ['.doc', '.docx', '.pdf', '.odt', '.rtf', '.txt', '.html', '.xls', '.xlsx', '.ppt', '.pptx']:
        from converters.doc_converter import DocConverter
        return DocConverter()

    if ext in ['.ttf', '.otf', '.woff', '.woff2', '.eot']:
        from converters.font_converter import FontConverter
        return FontConverter()

    return None

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    filename = str(uuid.uuid4()) + "_" + file.filename
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    return jsonify({"message": "File uploaded", "filename": filename, "path": filepath})

@app.route('/api/convert', methods=['POST'])
def convert_file():
    data = request.json
    input_filename = data.get('filename')
    target_format = data.get('target_format') # e.g., 'png', 'mp4'

    if not input_filename or not target_format:
        return jsonify({"error": "Missing arguments"}), 400

    input_path = os.path.join(UPLOAD_FOLDER, input_filename)
    if not os.path.exists(input_path):
         return jsonify({"error": "File not found"}), 404

    # Determine converter
    input_ext = os.path.splitext(input_path)[1].lower()
    converter = get_converter(input_ext)
    
    if not converter:
        return jsonify({"error": f"No converter found for {input_ext}"}), 400

    # Prepare output path
    output_filename = f"{os.path.splitext(input_filename)[0]}.{target_format}"
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)

    try:
        converter.convert(input_path, output_path)
        return jsonify({
            "message": "Conversion successful", 
            "output_filename": output_filename,
            "download_url": f"/api/download/{output_filename}"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "File Converter Backend is running"})

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(app.static_folder + '/' + path):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    try:
        import webview
        from threading import Thread

        def start_server():
            app.run(host='127.0.0.1', port=5000, debug=False)

        t = Thread(target=start_server)
        t.daemon = True
        t.start()

        log("Starting pywebview window...")
        webview.create_window('Universal File Converter', 'http://127.0.0.1:5000', width=1024, height=768)
        webview.start()
        
    except Exception as e:
        log(f"Runtime error: {e}")
        # Build might not have console, so we can't input() easily if it crashes before window.
        # But debug.log will catch it.

