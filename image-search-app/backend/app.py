import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# The directory where the images are stored (parent of this script's directory's parent)
# script is in /image-search-app/backend/
# images are in /Volumes/Extreme_Pro/Getdeals/Q SOKO PRODUCT IMAGES/
# so we go up two levels.
IMAGE_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

@app.route('/api/images')
def list_images():
    try:
        files = [f for f in os.listdir(IMAGE_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')) and not f.startswith('._')]
        return jsonify(files)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)

if __name__ == '__main__':
    print(f"Serving images from: {IMAGE_FOLDER}")
    app.run(debug=True, port=5000)
