# Image Search App (Local or Online Storage)

This app can load images either:

- directly from **Supabase Storage** (recommended for PUBLIC buckets; simplest), or
- via a **Flask backend** that lists images from local disk or S3-compatible storage.

## Architecture

- **Frontend** (React + Vite): loads a list of `{name,url}` items from either Supabase or the backend.
- **Backend** (Flask): returns a list of image items.
  - `STORAGE_MODE=local`: lists files from `IMAGE_FOLDER` and serves them at `/images/<filename>`.
  - `STORAGE_MODE=s3`: lists objects from a bucket/prefix and returns **presigned** `url` values.

## Backend configuration

### Local folder mode (default)

Environment variables:

- `STORAGE_MODE=local`
- `IMAGE_FOLDER=C:\path\to\images` (optional)

Run:

- `pip install -r backend/requirements.txt`
- `python backend/app.py`

### S3-compatible mode (AWS S3 / Cloudflare R2 / MinIO, etc.)

Environment variables:

- `STORAGE_MODE=s3`
- `S3_BUCKET=your-bucket-name`
- `S3_PREFIX=optional/prefix/`
- `S3_REGION=us-east-1` (optional depending on provider)
- `S3_ENDPOINT_URL=https://...` (optional; needed for non-AWS providers like R2/MinIO)
- `S3_PRESIGN_EXPIRES_SECONDS=3600` (optional)

Minimal IAM permissions for the backend credentials:

- `s3:ListBucket` on the bucket
- `s3:GetObject` on `bucket/prefix/*`

Run:

- `pip install -r backend/requirements.txt`
- `python backend/app.py`

### Supabase Storage (S3-compatible)

Supabase exposes an S3-compatible API endpoint. You can use the existing `STORAGE_MODE=s3` support in this repo.

Environment variables (example):

- `STORAGE_MODE=s3`
- `S3_ENDPOINT_URL=https://<your-project-ref>.supabase.co/storage/v1/s3`
- `S3_REGION=us-east-1` (commonly works; Supabase is S3-compatible but region is not always meaningful)
- `S3_BUCKET=<your-supabase-bucket-name>`
- `S3_PREFIX=images/` (optional)

AWS-style credentials (get these from your Supabase project's S3 settings):

- `AWS_ACCESS_KEY_ID=...`
- `AWS_SECRET_ACCESS_KEY=...`

Note: “listing all buckets” is typically not supported/needed here. This app lists objects inside a known bucket (`S3_BUCKET`) and optional prefix (`S3_PREFIX`).

## One-time upload (run on the colleague’s computer)

On the computer that has the images locally, upload them to the bucket:

- `pip install -r backend/requirements.txt`
- `python backend/upload_to_s3.py --folder "C:\path\to\images" --bucket your-bucket-name --prefix images/`

Tip: start with `--dry-run` to verify keys.

## Frontend configuration

Recommended (Supabase public bucket): create `frontend/.env` based on `frontend/.env.example`:

- `VITE_IMAGE_SOURCE=supabase`
- `VITE_SUPABASE_URL=...`
- `VITE_SUPABASE_ANON_KEY=...`
- `VITE_SUPABASE_BUCKET=...`
- `VITE_SUPABASE_PREFIX=` (empty if objects are at bucket root; set `images/` if you use a folder)

Backend mode (optional):

- `VITE_API_URL=http://127.0.0.1:5000/api/images`

Run:

- `cd frontend`
- `npm install`
- `npm run dev`
