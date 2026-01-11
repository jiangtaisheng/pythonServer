# Watermark Removal API

FastAPI-based service for removing watermarks from images and videos using LaMa model and OpenCV.

## Features

- ✅ Remove watermarks from images (JPG, PNG, WebP)
- ✅ Remove watermarks from videos (MP4, MOV, AVI)
- ✅ Process files from URL
- ✅ Async video processing with Celery
- ✅ Auto-detect watermark regions
- ✅ Custom mask support
- ✅ File upload and temporary storage management
- ✅ Automatic file cleanup

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Build and start all services
docker-compose up -d

# Check logs
docker-compose logs -f watermark-api

# Stop services
docker-compose down
```

### Manual Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Start Redis (required for Celery)
redis-server

# Start Celery worker (in separate terminal)
celery -A tasks.video_tasks.celery_app worker --loglevel=info

# Start FastAPI server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### 1. Remove Watermark from Image

**Endpoint:** `POST /api/v1/watermark/image`

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/watermark/image" \
  -F "sid=request123" \
  -F "file=@/path/to/image.png" \
  -F "mask=@/path/to/mask.png"
```

**Response:**
```json
{
  "sid": "request123",
  "status": "success",
  "result_url": "/api/v1/files/result_abc123.png"
}
```

### 2. Remove Watermark from Video

**Endpoint:** `POST /api/v1/watermark/video`

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/watermark/video" \
  -F "sid=request456" \
  -F "file=@/path/to/video.mp4" \
  -F 'mask_regions=[{"x": 100, "y": 100, "width": 200, "height": 50}]'
```

**Response:**
```json
{
  "sid": "request456",
  "task_id": "celery-task-id",
  "status": "processing",
  "message": "Video processing started"
}
```

### 3. Remove Watermark from URL

**Endpoint:** `POST /api/v1/watermark/url`

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/watermark/url" \
  -H "Content-Type: application/json" \
  -d '{
    "sid": "request789",
    "url": "https://example.com/image.png",
    "type": "image",
    "mask_regions": [
      {"x": 0, "y": 0, "width": 100, "height": 50}
    ]
  }'
```

**Response:**
```json
{
  "sid": "request789",
  "status": "success",
  "result_url": "/api/v1/files/result_xyz789.png"
}
```

### 4. Check Video Processing Status

**Endpoint:** `GET /api/v1/watermark/task/{task_id}`

**Request:**
```bash
curl "http://localhost:8000/api/v1/watermark/task/celery-task-id"
```

**Response:**
```json
{
  "task_id": "celery-task-id",
  "status": "completed",
  "progress": 100,
  "result_url": "/api/v1/files/result_video.mp4",
  "message": "Processing completed"
}
```

### 5. Download Result File

**Endpoint:** `GET /api/v1/files/{filename}`

**Request:**
```bash
curl -O "http://localhost:8000/api/v1/files/result_abc123.png"
```

## Configuration

Environment variables (see `.env.example`):

```bash
# Server
HOST=0.0.0.0
PORT=8000
DEBUG=false

# Redis
REDIS_URL=redis://localhost:6379/0

# File Limits
MAX_IMAGE_SIZE_MB=20
MAX_VIDEO_SIZE_MB=500
FILE_RETENTION_HOURS=1

# Storage
STORAGE_PATH=./storage

# Processing
USE_GPU=false
MODEL_NAME=lama
```

## Mask Formats

### Binary Mask Image
- White pixels (255) = watermark area to remove
- Black pixels (0) = keep original
- PNG or JPG format

### Mask Regions (JSON)
```json
{
  "mask_regions": [
    {"x": 100, "y": 50, "width": 200, "height": 80},
    {"x": 300, "y": 200, "width": 150, "height": 60}
  ]
}
```

## Python Client Example

```python
import httpx

async def remove_watermark(image_path: str):
    async with httpx.AsyncClient() as client:
        with open(image_path, 'rb') as f:
            files = {'file': ('image.png', f, 'image/png')}
            data = {'sid': 'my-request-123'}

            response = await client.post(
                'http://localhost:8000/api/v1/watermark/image',
                files=files,
                data=data
            )

            result = response.json()
            if result['status'] == 'success':
                # Download result
                result_response = await client.get(
                    f"http://localhost:8000{result['result_url']}"
                )
                with open('output.png', 'wb') as out:
                    out.write(result_response.content)
                print("Watermark removed successfully!")
```

## JavaScript/Node.js Client Example

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

async function removeWatermark(imagePath) {
  const form = new FormData();
  form.append('sid', 'my-request-123');
  form.append('file', fs.createReadStream(imagePath));

  const response = await axios.post(
    'http://localhost:8000/api/v1/watermark/image',
    form,
    { headers: form.getHeaders() }
  );

  if (response.data.status === 'success') {
    // Download result
    const resultUrl = `http://localhost:8000${response.data.result_url}`;
    const resultResponse = await axios({
      method: 'GET',
      url: resultUrl,
      responseType: 'stream'
    });

    const writer = fs.createWriteStream('output.png');
    resultResponse.data.pipe(writer);

    return new Promise((resolve, reject) => {
      writer.on('finish', resolve);
      writer.on('error', reject);
    });
  }
}
```

## Testing

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Run specific test
pytest tests/test_watermark_api.py::TestImageWatermarkRemoval::test_remove_watermark_success -v
```

## Development

```bash
# Format code
black .
isort .

# Run linter
flake8
```

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌───────────────────────────────────────────┐
│           FastAPI Application             │
│  (Image/Video/URL Watermark Endpoints)    │
└──────────────┬────────────────────────────┘
               │
               ▼
┌───────────────────────────────────────────┐
│      Processing Services                  │
│  - ImageProcessor (LaMa/OpenCV)           │
│  - VideoProcessor (Frame-by-frame)        │
│  - UrlDownloader                          │
└──────────────┬────────────────────────────┘
               │
               ▼
┌───────────────────────────────────────────┐
│         Celery Task Queue                 │
│      (Async Video Processing)             │
└──────────────┬────────────────────────────┘
               │
               ▼
┌───────────────────────────────────────────┐
│         Storage Manager                   │
│    (Temp Files + Auto Cleanup)            │
└───────────────────────────────────────────┘
```

## Performance Tips

1. **Images**: Processing time < 10s for images < 5MB
2. **Videos**: Processing time varies; use task status polling
3. **GPU**: Enable GPU for 10x faster LaMa model inference
4. **File Size**: Compress large images/videos before upload

## Limitations

- Max image size: 20MB
- Max video size: 500MB
- Files are retained for 1 hour after processing
- Watermark detection is automatic but not 100% accurate
- Video processing time depends on resolution and length

## Troubleshooting

### Redis Connection Error
```bash
# Start Redis
redis-server
# Or with Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### CUDA/GPU Error
```bash
# Use CPU mode (default)
export USE_GPU=false
```

### Port Already in Use
```bash
# Change port
export PORT=8001
uvicorn main:app --port 8001
```

## License

MIT

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request
