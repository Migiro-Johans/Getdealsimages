import argparse
import mimetypes
import os
from pathlib import Path

import boto3

ALLOWED_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.gif', '.webp')


def is_image_file(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in ALLOWED_EXTENSIONS and not path.name.startswith('._')


def upload_folder(
    folder: Path,
    bucket: str,
    prefix: str,
    region: str | None,
    endpoint_url: str | None,
    dry_run: bool,
):
    client = boto3.client('s3', region_name=region or None, endpoint_url=endpoint_url or None)

    prefix = (prefix or '').lstrip('/')
    if prefix and not prefix.endswith('/'):
        prefix += '/'

    count = 0
    for path in folder.rglob('*'):
        if not is_image_file(path):
            continue

        rel = path.relative_to(folder).as_posix()
        key = f"{prefix}{rel}"

        content_type, _ = mimetypes.guess_type(str(path))
        extra_args = {}
        if content_type:
            extra_args['ContentType'] = content_type

        if dry_run:
            print(f"DRY RUN: {path} -> s3://{bucket}/{key}")
        else:
            print(f"Uploading: {path} -> s3://{bucket}/{key}")
            client.upload_file(str(path), bucket, key, ExtraArgs=extra_args or None)

        count += 1

    print(f"Done. Uploaded {count} image(s).")


def main():
    parser = argparse.ArgumentParser(description='Upload a folder of images to an S3-compatible bucket.')
    parser.add_argument('--folder', required=True, help='Local folder containing images')
    parser.add_argument('--bucket', required=True, help='Bucket name')
    parser.add_argument('--prefix', default='', help='Key prefix (e.g. images/)')
    parser.add_argument('--region', default=os.environ.get('S3_REGION', ''), help='Region (optional)')
    parser.add_argument('--endpoint-url', default=os.environ.get('S3_ENDPOINT_URL', ''), help='S3 endpoint URL (optional)')
    parser.add_argument('--dry-run', action='store_true', help='Print what would be uploaded')
    args = parser.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.exists() or not folder.is_dir():
        raise SystemExit(f"Folder does not exist or is not a directory: {folder}")

    upload_folder(
        folder=folder,
        bucket=args.bucket,
        prefix=args.prefix,
        region=(args.region.strip() or None),
        endpoint_url=(args.endpoint_url.strip() or None),
        dry_run=args.dry_run,
    )


if __name__ == '__main__':
    main()
