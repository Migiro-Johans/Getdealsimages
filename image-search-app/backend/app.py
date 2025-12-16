import os

from flask import Flask, jsonify, send_from_directory, url_for
from flask_cors import CORS

try:
    import boto3
except Exception:  
    boto3 = None

app = Flask(__name__)
CORS(app)

STORAGE_MODE = os.environ.get('STORAGE_MODE', 'local').strip().lower()

IMAGE_FOLDER = os.environ.get(
    'IMAGE_FOLDER',
    os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')),
)

S3_BUCKET = os.environ.get('S3_BUCKET', '').strip()
S3_PREFIX = os.environ.get('S3_PREFIX', '').lstrip('/')
S3_REGION = os.environ.get('S3_REGION', '').strip() or None
S3_ENDPOINT_URL = os.environ.get('S3_ENDPOINT_URL', '').strip() or None
S3_PRESIGN_EXPIRES_SECONDS = int(os.environ.get('S3_PRESIGN_EXPIRES_SECONDS', '3600'))

ALLOWED_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.gif', '.webp')


def _is_image_key(name: str) -> bool:
    lowered = name.lower()
    return lowered.endswith(ALLOWED_EXTENSIONS) and not os.path.basename(lowered).startswith('._')


def _s3_client():
    if boto3 is None:
        raise RuntimeError('boto3 is not installed; cannot use STORAGE_MODE=s3')

    return boto3.client(
        's3',
        region_name=S3_REGION,
        endpoint_url=S3_ENDPOINT_URL,
    )


def _require_s3_config():
    if not S3_BUCKET:
        raise RuntimeError('S3_BUCKET is required when STORAGE_MODE=s3')

@app.route('/api/images')
def list_images():
    try:
        if STORAGE_MODE == 's3':
            _require_s3_config()
            client = _s3_client()

            continuation_token = None
            results = []

            while True:
                params = {
                    'Bucket': S3_BUCKET,
                    'Prefix': S3_PREFIX or None,
                    'MaxKeys': 1000,
                }
                params = {k: v for k, v in params.items() if v is not None}
                if continuation_token:
                    params['ContinuationToken'] = continuation_token

                resp = client.list_objects_v2(**params)
                for obj in resp.get('Contents', []) or []:
                    key = obj.get('Key')
                    if not key:
                        continue
                    if not _is_image_key(key):
                        continue

                    url = client.generate_presigned_url(
                        'get_object',
                        Params={'Bucket': S3_BUCKET, 'Key': key},
                        ExpiresIn=S3_PRESIGN_EXPIRES_SECONDS,
                    )
                    results.append({'name': os.path.basename(key), 'key': key, 'url': url})

                if resp.get('IsTruncated'):
                    continuation_token = resp.get('NextContinuationToken')
                    continue
                break

            return jsonify(results)

        
        files = [
            f
            for f in os.listdir(IMAGE_FOLDER)
            if _is_image_key(f)
        ]
        items = [
            {
                'name': f,
                'url': url_for('serve_image', filename=f, _external=True),
            }
            for f in files
        ]
        return jsonify(items)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)

if __name__ == '__main__':
    print(f"STORAGE_MODE: {STORAGE_MODE}")
    if STORAGE_MODE == 's3':
        print(f"Serving images from S3 bucket: {S3_BUCKET} prefix: {S3_PREFIX or '(none)'}")
    else:
        print(f"Serving images from local folder: {IMAGE_FOLDER}")
    app.run(debug=True, port=5000)
