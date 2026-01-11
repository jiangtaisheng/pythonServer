# Watermark Removal API Specification

## ADDED Requirements

### Requirement: Image Watermark Removal API

The system SHALL provide an HTTP POST endpoint at `/api/v1/watermark/image` that accepts an image file and returns the image with watermarks removed.

The endpoint SHALL accept `multipart/form-data` with the following fields:
- `sid` (required): Request tracking identifier
- `file` (required): Image file (JPG, PNG, WebP)
- `mask` (optional): Binary mask indicating watermark regions

The endpoint SHALL return a JSON response containing:
- `sid`: The request tracking identifier
- `status`: Processing status ("success" or "error")
- `result_url`: URL to download the processed image
- `message`: Error message (when status is "error")

#### Scenario: Successful image watermark removal
- **WHEN** a valid image file is uploaded with a valid sid
- **THEN** the system processes the image and removes detected watermarks
- **AND** returns status "success" with a result_url to download the processed image

#### Scenario: Invalid image format
- **WHEN** an unsupported file format is uploaded
- **THEN** the system returns status "error" with message "Unsupported image format"

#### Scenario: Image file too large
- **WHEN** an image file exceeding 20MB is uploaded
- **THEN** the system returns status "error" with message "File size exceeds limit"

#### Scenario: Missing required field
- **WHEN** the sid field is not provided
- **THEN** the system returns HTTP 422 with validation error details

---

### Requirement: Video Watermark Removal API

The system SHALL provide an HTTP POST endpoint at `/api/v1/watermark/video` that accepts a video file and initiates asynchronous watermark removal processing.

The endpoint SHALL accept `multipart/form-data` with the following fields:
- `sid` (required): Request tracking identifier
- `file` (required): Video file (MP4, MOV, AVI)
- `mask_regions` (optional): JSON defining watermark regions to remove

The endpoint SHALL return a JSON response containing:
- `sid`: The request tracking identifier
- `task_id`: Unique identifier for the processing task
- `status`: Initial status ("processing")

#### Scenario: Successful video task creation
- **WHEN** a valid video file is uploaded with a valid sid
- **THEN** the system creates an asynchronous processing task
- **AND** returns status "processing" with a task_id for status polling

#### Scenario: Invalid video format
- **WHEN** an unsupported video format is uploaded
- **THEN** the system returns status "error" with message "Unsupported video format"

#### Scenario: Video file too large
- **WHEN** a video file exceeding 500MB is uploaded
- **THEN** the system returns status "error" with message "File size exceeds limit"

---

### Requirement: URL Watermark Removal API

The system SHALL provide an HTTP POST endpoint at `/api/v1/watermark/url` that accepts a URL pointing to an image or video and processes it for watermark removal.

The endpoint SHALL accept `application/json` with the following fields:
- `sid` (required): Request tracking identifier
- `url` (required): URL of the image or video to process
- `type` (required): Content type ("image" or "video")
- `mask` (optional): Mask configuration for watermark regions

The endpoint SHALL:
- Download the file from the provided URL
- Validate the file type matches the specified type
- Process the file using the appropriate handler (image or video)
- Return the same response format as the corresponding direct upload endpoint

#### Scenario: Successful URL image processing
- **WHEN** a valid image URL is provided with type "image"
- **THEN** the system downloads the image and processes it synchronously
- **AND** returns status "success" with a result_url

#### Scenario: Successful URL video processing
- **WHEN** a valid video URL is provided with type "video"
- **THEN** the system downloads the video and creates an async processing task
- **AND** returns status "processing" with a task_id

#### Scenario: URL download failure
- **WHEN** the provided URL is unreachable or times out
- **THEN** the system returns status "error" with message "Failed to download file from URL"

#### Scenario: Content type mismatch
- **WHEN** the downloaded file type does not match the specified type
- **THEN** the system returns status "error" with message "Content type mismatch"

---

### Requirement: Task Status Query API

The system SHALL provide an HTTP GET endpoint at `/api/v1/watermark/task/{task_id}` to query the status of asynchronous video processing tasks.

The endpoint SHALL return a JSON response containing:
- `task_id`: The task identifier
- `status`: Current status ("processing", "completed", or "failed")
- `progress`: Processing progress percentage (0-100)
- `result_url`: URL to download the result (when status is "completed")
- `message`: Error message (when status is "failed")

#### Scenario: Query processing task
- **WHEN** querying a task that is still processing
- **THEN** the system returns status "processing" with current progress

#### Scenario: Query completed task
- **WHEN** querying a task that has completed successfully
- **THEN** the system returns status "completed" with result_url

#### Scenario: Query failed task
- **WHEN** querying a task that has failed
- **THEN** the system returns status "failed" with error message

#### Scenario: Query non-existent task
- **WHEN** querying a task_id that does not exist
- **THEN** the system returns HTTP 404 with message "Task not found"

---

### Requirement: File Storage and Cleanup

The system SHALL manage temporary file storage for uploaded and processed files.

Requirements:
- Processed files SHALL be stored locally and accessible via result_url
- Files SHALL be retained for at least 1 hour after processing completion
- The system SHALL automatically clean up expired files
- The system SHALL enforce file size limits (20MB for images, 500MB for videos)

#### Scenario: File retention
- **WHEN** a file is processed successfully
- **THEN** the result is accessible via result_url for at least 1 hour

#### Scenario: File cleanup
- **WHEN** a file has been stored for more than 1 hour
- **THEN** the system removes the file during the next cleanup cycle

#### Scenario: File size validation
- **WHEN** a file exceeding size limits is uploaded
- **THEN** the upload is rejected before processing begins
