"""Private S3 attachment storage helpers.

Configuration is read lazily so the application can start and serve normal task
pages when S3 is not configured. Boto3 uses its default credential provider
chain; no access keys are read from application configuration.

S3 operations are intentionally limited to PutObject and GetObject (plus local
presigned GET URL generation). The application never calls S3 deletion APIs.
"""

import os
from dataclasses import dataclass

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from werkzeug.utils import secure_filename

ATTACHMENT_OBJECT_KEY_TEMPLATE = "tasks/{task_id}/attachment"
DEFAULT_PRESIGN_EXPIRES_SECONDS = 300
DEFAULT_MAX_UPLOAD_BYTES = 5_242_880
MAX_PRESIGN_EXPIRES_SECONDS = 604_800
MAX_FILENAME_LENGTH = 255
MULTIPART_OVERHEAD_BYTES = 65_536

# Explicit server-side file-type policy. Validation checks only the sanitized
# filename extension and the client-declared multipart MIME type; it does not
# inspect file bytes or magic numbers. Extensions are matched case-insensitively
# (lowercased) against this fixed allowlist:
#   .pdf  -> application/pdf
#   .doc  -> application/msword
#   .docx -> application/vnd.openxmlformats-officedocument.wordprocessingml.document
#   .ppt  -> application/vnd.ms-powerpoint
#   .pptx -> application/vnd.openxmlformats-officedocument.presentationml.presentation
#   .xls  -> application/vnd.ms-excel
#   .xlsx -> application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
#   .txt  -> text/plain
#   .csv  -> text/csv, application/csv, text/plain
#   .rtf  -> application/rtf, text/rtf
#   .odt  -> application/vnd.oasis.opendocument.text
#   .ods  -> application/vnd.oasis.opendocument.spreadsheet
#   .odp  -> application/vnd.oasis.opendocument.presentation
#   .png  -> image/png
#   .jpg  -> image/jpeg
#   .jpeg -> image/jpeg
# A missing/blank declared MIME type or application/octet-stream is accepted
# for an allowed extension and stored using the first (canonical) MIME type in
# its tuple. Any other declared MIME type must match the extension's tuple.
ALLOWED_ATTACHMENT_TYPES = {
    ".pdf": ("application/pdf",),
    ".doc": ("application/msword",),
    ".docx": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ),
    ".ppt": ("application/vnd.ms-powerpoint",),
    ".pptx": (
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ),
    ".xls": ("application/vnd.ms-excel",),
    ".xlsx": (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ),
    ".txt": ("text/plain",),
    ".csv": ("text/csv", "application/csv", "text/plain"),
    ".rtf": ("application/rtf", "text/rtf"),
    ".odt": ("application/vnd.oasis.opendocument.text",),
    ".ods": ("application/vnd.oasis.opendocument.spreadsheet",),
    ".odp": ("application/vnd.oasis.opendocument.presentation",),
    ".png": ("image/png",),
    ".jpg": ("image/jpeg",),
    ".jpeg": ("image/jpeg",),
}


class S3ConfigurationError(RuntimeError):
    """Raised when attachment storage configuration is missing or invalid."""


class AttachmentValidationError(ValueError):
    """Raised when an uploaded attachment fails server-side validation."""


class AttachmentStorageError(RuntimeError):
    """Raised when an S3 operation fails; the original error is chained."""


@dataclass(frozen=True)
class S3Settings:
    bucket_name: str
    region: str
    presign_expires_seconds: int
    max_upload_bytes: int


def load_s3_settings(config):
    """Load and validate S3 settings from Flask configuration."""
    bucket_name = str(config.get("S3_BUCKET_NAME") or "").strip()
    region = str(config.get("AWS_REGION") or "").strip()
    if not bucket_name or not region:
        raise S3ConfigurationError(
            "S3 attachment storage is not configured. "
            "Set S3_BUCKET_NAME and AWS_REGION."
        )

    presign_expires_seconds = _positive_int(
        config.get("S3_PRESIGN_EXPIRES_SECONDS"),
        "S3_PRESIGN_EXPIRES_SECONDS",
        DEFAULT_PRESIGN_EXPIRES_SECONDS,
    )
    if presign_expires_seconds > MAX_PRESIGN_EXPIRES_SECONDS:
        raise S3ConfigurationError(
            "S3_PRESIGN_EXPIRES_SECONDS must be 604800 seconds or fewer."
        )

    max_upload_bytes = _positive_int(
        config.get("S3_MAX_UPLOAD_BYTES"),
        "S3_MAX_UPLOAD_BYTES",
        DEFAULT_MAX_UPLOAD_BYTES,
    )

    return S3Settings(
        bucket_name=bucket_name,
        region=region,
        presign_expires_seconds=presign_expires_seconds,
        max_upload_bytes=max_upload_bytes,
    )


def attachment_request_limit(configured_max_upload_bytes):
    """Return the bounded request-body ceiling for multipart uploads.

    The limit is the configured attachment size plus a fixed multipart envelope
    overhead. Malformed optional configuration falls back to the default upload
    size so the application can still start; attachment routes report the
    configuration error when used.
    """
    try:
        max_upload_bytes = _positive_int(
            configured_max_upload_bytes,
            "S3_MAX_UPLOAD_BYTES",
            DEFAULT_MAX_UPLOAD_BYTES,
        )
    except S3ConfigurationError:
        max_upload_bytes = DEFAULT_MAX_UPLOAD_BYTES
    return max_upload_bytes + MULTIPART_OVERHEAD_BYTES


def validate_attachment_upload(file_storage, max_upload_bytes):
    """Validate an uploaded file and return its bytes and safe metadata.

    Validation uses only the sanitized filename extension, the client-declared
    multipart MIME type, and actual byte length. File contents are not inspected
    for magic bytes or verified against the declared type.
    """
    if file_storage is None or not file_storage.filename:
        raise AttachmentValidationError("Choose a file to upload.")

    filename = secure_filename(file_storage.filename)
    if not filename:
        raise AttachmentValidationError("Choose a file with a valid filename.")
    if len(filename) > MAX_FILENAME_LENGTH:
        raise AttachmentValidationError(
            f"Filename must be {MAX_FILENAME_LENGTH} characters or fewer."
        )

    extension = os.path.splitext(filename)[1].lower()
    allowed_content_types = ALLOWED_ATTACHMENT_TYPES.get(extension)
    if not allowed_content_types:
        raise AttachmentValidationError(
            "Unsupported file type. Upload a PDF, Office document, text file, "
            "or image."
        )

    declared_content_type = (
        (file_storage.mimetype or "").split(";", 1)[0].strip().lower()
    )
    if (
        declared_content_type
        and declared_content_type not in allowed_content_types
        and declared_content_type != "application/octet-stream"
    ):
        raise AttachmentValidationError(
            "The file type does not match the selected file."
        )

    content_type = (
        declared_content_type
        if declared_content_type in allowed_content_types
        else allowed_content_types[0]
    )

    data = file_storage.stream.read(max_upload_bytes + 1)
    if not data:
        raise AttachmentValidationError("The selected file is empty.")
    if len(data) > max_upload_bytes:
        raise AttachmentValidationError(
            f"Attachment must be {max_upload_bytes} bytes or smaller."
        )

    if not _matches_file_signature(extension, data):
        raise AttachmentValidationError(
            "The file contents do not match the selected file type."
        )

    return data, filename, content_type


def attachment_object_key(task_id):
    return ATTACHMENT_OBJECT_KEY_TEMPLATE.format(task_id=task_id)


def create_s3_client(settings):
    """Create an S3 client using boto3's default credential provider chain."""
    return boto3.client(
        "s3",
        region_name=settings.region,
        config=Config(signature_version="s3v4"),
    )


def _put_object(settings, object_key, data, content_type, failure_message):
    try:
        client = create_s3_client(settings)
        client.put_object(
            Bucket=settings.bucket_name,
            Key=object_key,
            Body=data,
            ContentLength=len(data),
            ContentType=content_type,
        )
    except (BotoCoreError, ClientError) as error:
        raise AttachmentStorageError(failure_message) from error


def upload_attachment(settings, task_id, data, content_type):
    """Upload attachment bytes to the task's stable S3 key using PutObject."""
    key = attachment_object_key(task_id)
    _put_object(
        settings,
        key,
        data,
        content_type,
        "S3 attachment upload failed.",
    )
    return key


def read_attachment(settings, object_key):
    """Read current attachment bytes and content type using GetObject."""
    try:
        client = create_s3_client(settings)
        response = client.get_object(
            Bucket=settings.bucket_name,
            Key=object_key,
        )
        body = response.get("Body")
        if body is None:
            raise AttachmentStorageError("S3 attachment read failed.")
        try:
            data = body.read()
        finally:
            close = getattr(body, "close", None)
            if close is not None:
                close()
    except (BotoCoreError, ClientError) as error:
        raise AttachmentStorageError("S3 attachment read failed.") from error

    return data, response.get("ContentType")


def restore_attachment(settings, object_key, data, content_type):
    """Restore a previously read object at the same key using PutObject."""
    _put_object(
        settings,
        object_key,
        data,
        content_type,
        "S3 attachment restore failed.",
    )


def generate_download_url(settings, object_key, filename, content_type):
    """Generate a short-lived presigned GET URL for an attachment."""
    try:
        client = create_s3_client(settings)
        return client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": settings.bucket_name,
                "Key": object_key,
                "ResponseContentDisposition": (
                    f'attachment; filename="{filename}"'
                ),
                "ResponseContentType": content_type,
            },
            ExpiresIn=settings.presign_expires_seconds,
        )
    except (BotoCoreError, ClientError) as error:
        raise AttachmentStorageError(
            "S3 attachment download URL could not be generated."
        ) from error


def _positive_int(value, name, default):
    if value is None or value == "":
        return default
    try:
        parsed = int(value)
    except (TypeError, ValueError) as error:
        raise S3ConfigurationError(
            f"{name} must be a positive integer."
        ) from error
    if parsed <= 0:
        raise S3ConfigurationError(f"{name} must be a positive integer.")
    return parsed



def _matches_file_signature(extension, data):
    """Check basic file signatures without extracting archive contents."""
    if extension == ".pdf":
        return data[:1024].lstrip().startswith(b"%PDF-")
    if extension == ".png":
        return data.startswith(b"\\x89PNG\\r\\n\\x1a\\n")
    if extension in {".jpg", ".jpeg"}:
        return data.startswith(b"\\xff\\xd8\\xff")
    if extension in {".doc", ".ppt", ".xls"}:
        return data.startswith(b"\\xd0\\xcf\\x11\\xe0\\xa1\\xb1\\x1a\\xe1")
    if extension in {".docx", ".pptx", ".xlsx", ".odt", ".ods", ".odp"}:
        return zipfile.is_zipfile(io.BytesIO(data))
    if extension == ".rtf":
        return data.lstrip(b"\\xef\\xbb\\xbf\\x00\\t\\r\\n ").startswith(b"{\\\\rtf")
    if extension in {".txt", ".csv"}:
        try:
            data.decode("utf-8-sig")
            return True
        except UnicodeDecodeError:
            return False
    return False
