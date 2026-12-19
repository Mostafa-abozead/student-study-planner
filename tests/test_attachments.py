from io import BytesIO
import zipfile

import pytest
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from app import create_app, storage
from app.models import Task, TaskAttachment, db
from tests.conftest import task_payload

EXPECTED_ALLOWED_ATTACHMENT_TYPES = {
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


class FakeS3Client:
    def __init__(self):
        self.objects = {}
        self.put_attempts = 0
        self.put_attempts_log = []
        self.put_calls = []
        self.get_calls = []
        self.presign_calls = []
        self.delete_calls = []
        self.delete_version_calls = []
        self.upload_error = None
        self.put_errors_by_attempt = {}
        self.get_error = None
        self.presign_error = None

    def put_object(self, **kwargs):
        self.put_attempts += 1
        self.put_attempts_log.append(kwargs)
        error = self.put_errors_by_attempt.get(
            self.put_attempts, self.upload_error
        )
        if error is not None:
            raise error
        self.put_calls.append(kwargs)
        self.objects[(kwargs["Bucket"], kwargs["Key"])] = (
            kwargs["Body"],
            kwargs["ContentType"],
        )
        return {}

    def get_object(self, **kwargs):
        self.get_calls.append(kwargs)
        if self.get_error is not None:
            raise self.get_error
        data, content_type = self.objects[
            (kwargs["Bucket"], kwargs["Key"])
        ]
        return {"Body": BytesIO(data), "ContentType": content_type}

    def generate_presigned_url(self, **kwargs):
        if self.presign_error is not None:
            raise self.presign_error
        self.presign_calls.append(kwargs)
        return "https://example.test/presigned-download"

    def delete_object(self, **kwargs):
        self.delete_calls.append(kwargs)
        return {}

    def delete_object_version(self, **kwargs):
        self.delete_version_calls.append(kwargs)
        return {}


@pytest.fixture
def s3_config(app):
    app.config.update(
        S3_BUCKET_NAME="test-bucket",
        AWS_REGION="us-east-1",
        S3_PRESIGN_EXPIRES_SECONDS=300,
        S3_MAX_UPLOAD_BYTES=5_242_880,
    )
    return app


@pytest.fixture
def fake_s3(monkeypatch):
    fake = FakeS3Client()
    monkeypatch.setattr(
        storage, "create_s3_client", lambda settings: fake
    )
    return fake


def _sample_attachment_bytes(filename):
    extension = filename.rsplit(".", 1)[-1].lower()
    if extension == "pdf":
        return b"%PDF-1.4 test attachment"
    if extension in {"doc", "ppt", "xls"}:
        return bytes.fromhex("d0cf11e0a1b11ae1") + b"test"
    if extension in {"docx", "pptx", "xlsx", "odt", "ods", "odp"}:
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("mimetype", "application/test")
        return buffer.getvalue()
    if extension == "rtf":
        return b"{\\rtf1 test}"
    if extension == "png":
        return bytes.fromhex("89504e470d0a1a0a") + b"test"
    if extension in {"jpg", "jpeg"}:
        return bytes.fromhex("ffd8ff") + b"test"
    return b"0123456789"


def upload_attachment(
    client,
    task_id,
    data=None,
    filename="notes.pdf",
    content_type="application/pdf",
):
    if data is None:
        data = _sample_attachment_bytes(filename)
    return client.post(
        f"/tasks/{task_id}/attachments",
        data={"attachment": (BytesIO(data), filename, content_type)},
    )


def attachment_count(app):
    with app.app_context():
        return db.session.scalar(
            select(func.count()).select_from(TaskAttachment)
        )


def add_attachment_metadata(app, task_id):
    with app.app_context():
        db.session.add(
            TaskAttachment(
                task_id=task_id,
                object_key=f"tasks/{task_id}/attachment",
                original_filename="old.pdf",
                content_type="application/pdf",
                size_bytes=7,
            )
        )
        db.session.commit()


def test_file_type_policy_is_explicit_and_unchanged():
    assert storage.ALLOWED_ATTACHMENT_TYPES == EXPECTED_ALLOWED_ATTACHMENT_TYPES


def test_upload_attachment_success(client, s3_config, create_task, fake_s3):
    task_id = create_task()
    data = b"%PDF-1.4 attachment contents"

    response = upload_attachment(client, task_id, data=data)

    assert response.status_code == 302
    assert response.headers["Location"].endswith(f"/tasks/{task_id}")
    assert len(fake_s3.put_calls) == 1
    put_call = fake_s3.put_calls[0]
    assert put_call["Bucket"] == "test-bucket"
    assert put_call["Key"] == f"tasks/{task_id}/attachment"
    assert put_call["Body"] == data
    assert put_call["ContentLength"] == len(data)
    assert put_call["ContentType"] == "application/pdf"
    assert "ACL" not in put_call

    with s3_config.app_context():
        task = db.session.get(Task, task_id)
        attachment = task.attachment
        assert attachment is not None
        assert attachment.object_key == f"tasks/{task_id}/attachment"
        assert attachment.original_filename == "notes.pdf"
        assert attachment.content_type == "application/pdf"
        assert attachment.size_bytes == len(data)

    detail = client.get(f"/tasks/{task_id}")
    assert detail.status_code == 200
    assert b"notes.pdf" in detail.data
    assert b"Download attachment" in detail.data


def test_upload_replaces_one_current_attachment(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()

    assert upload_attachment(client, task_id).status_code == 302
    response = upload_attachment(
        client,
        task_id,
        data=b"%PDF-1.4 replacement",
        filename="replacement.pdf",
    )

    assert response.status_code == 302
    assert [call["Key"] for call in fake_s3.put_calls] == [
        f"tasks/{task_id}/attachment",
        f"tasks/{task_id}/attachment",
    ]
    assert len(fake_s3.get_calls) == 1
    assert fake_s3.get_calls[0]["Key"] == f"tasks/{task_id}/attachment"
    with s3_config.app_context():
        attachments = db.session.scalars(select(TaskAttachment)).all()
        assert len(attachments) == 1
        assert attachments[0].original_filename == "replacement.pdf"


@pytest.mark.parametrize(
    ("filename", "declared", "stored"),
    [
        ("notes.pdf", "application/pdf", "application/pdf"),
        (
            "notes.docx",
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document",
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document",
        ),
        ("notes.csv", "text/csv", "text/csv"),
        ("notes.csv", "text/plain", "text/plain"),
        ("notes.rtf", "text/rtf", "text/rtf"),
        ("notes.png", "image/png", "image/png"),
    ],
)
def test_declared_mime_matches_extension_allowlist(
    client, s3_config, create_task, fake_s3, filename, declared, stored
):
    task_id = create_task()

    response = upload_attachment(
        client,
        task_id,
        filename=filename,
        content_type=declared,
    )

    assert response.status_code == 302
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment.content_type == stored
        assert attachment.original_filename == filename


@pytest.mark.parametrize(
    ("extension", "canonical"),
    sorted(
        (extension, types[0])
        for extension, types in EXPECTED_ALLOWED_ATTACHMENT_TYPES.items()
    ),
)
def test_missing_mime_uses_canonical_type_for_allowed_extension(
    client, s3_config, create_task, fake_s3, extension, canonical
):
    task_id = create_task()
    filename = f"study{extension}"

    response = upload_attachment(
        client,
        task_id,
        filename=filename,
        content_type="",
    )

    assert response.status_code == 302
    assert fake_s3.put_calls[0]["ContentType"] == canonical
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment.content_type == canonical


def test_octet_stream_uses_canonical_type_based_on_extension(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()

    response = upload_attachment(
        client,
        task_id,
        filename="notes.pdf",
        content_type="application/octet-stream",
    )

    assert response.status_code == 302
    assert fake_s3.put_calls[0]["ContentType"] == "application/pdf"
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment.content_type == "application/pdf"


def test_path_traversal_filename_is_sanitized_and_does_not_control_key(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()

    response = upload_attachment(
        client,
        task_id,
        filename="../../evil.pdf",
    )

    assert response.status_code == 302
    expected_key = f"tasks/{task_id}/attachment"
    assert fake_s3.put_calls[0]["Key"] == expected_key
    assert "evil" not in fake_s3.put_calls[0]["Key"]
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment.object_key == expected_key
        assert attachment.original_filename == "evil.pdf"


def test_non_ascii_filename_is_sanitized_for_allowed_extension(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()

    accepted = upload_attachment(
        client,
        task_id,
        filename="résumé.pdf",
    )
    assert accepted.status_code == 302
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment.original_filename == "resume.pdf"
        assert attachment.object_key == f"tasks/{task_id}/attachment"


def test_non_latin_filename_is_rejected_when_sanitized_extension_is_lost(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()

    response = upload_attachment(
        client,
        task_id,
        filename="ملف.pdf",
    )

    assert response.status_code == 400
    assert b"Unsupported file type" in response.data
    assert attachment_count(s3_config) == 0
    assert fake_s3.put_calls == []


def test_download_attachment_redirects_to_presigned_url(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()
    assert upload_attachment(client, task_id).status_code == 302

    response = client.get(f"/tasks/{task_id}/attachment")

    assert response.status_code == 302
    assert response.headers["Location"] == (
        "https://example.test/presigned-download"
    )
    assert len(fake_s3.presign_calls) == 1
    presign_call = fake_s3.presign_calls[0]
    assert presign_call["ClientMethod"] == "get_object"
    assert presign_call["ExpiresIn"] == 300
    assert presign_call["Params"] == {
        "Bucket": "test-bucket",
        "Key": f"tasks/{task_id}/attachment",
        "ResponseContentDisposition": 'attachment; filename="notes.pdf"',
        "ResponseContentType": "application/pdf",
    }
    assert "ACL" not in presign_call["Params"]
    assert "ACL" not in presign_call


def test_missing_task_attachment_download_returns_404(client, s3_config, create_task):
    task_id = create_task()

    response = client.get(f"/tasks/{task_id}/attachment")

    assert response.status_code == 404


def test_nonexistent_task_returns_404(client, s3_config, fake_s3):
    response = upload_attachment(client, 9999)

    assert response.status_code == 404
    assert client.get("/tasks/9999/attachment").status_code == 404
    assert fake_s3.put_calls == []


def test_missing_file_is_rejected(client, s3_config, create_task, fake_s3):
    task_id = create_task()

    response = client.post(f"/tasks/{task_id}/attachments", data={})

    assert response.status_code == 400
    assert b"Choose a file to upload." in response.data
    assert attachment_count(s3_config) == 0
    assert fake_s3.put_calls == []


def test_empty_file_is_rejected(client, s3_config, create_task, fake_s3):
    task_id = create_task()

    response = upload_attachment(client, task_id, data=b"")

    assert response.status_code == 400
    assert b"The selected file is empty." in response.data
    assert attachment_count(s3_config) == 0
    assert fake_s3.put_calls == []


def test_exact_configured_maximum_size_is_accepted(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()
    s3_config.config["S3_MAX_UPLOAD_BYTES"] = 10
    data = b"0123456789"

    response = upload_attachment(
        client, task_id, data=data, filename="notes.txt",
        content_type="text/plain",
    )

    assert response.status_code == 302
    assert len(data) == 10
    assert fake_s3.put_calls[0]["Body"] == data
    assert fake_s3.put_calls[0]["ContentLength"] == 10
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment.size_bytes == 10


def test_file_exceeding_configured_size_is_rejected(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()
    s3_config.config["S3_MAX_UPLOAD_BYTES"] = 10

    response = upload_attachment(client, task_id, data=b"x" * 11)

    assert response.status_code == 400
    assert b"Attachment must be 10 bytes or smaller." in response.data
    assert attachment_count(s3_config) == 0
    assert fake_s3.put_calls == []


def test_oversized_multipart_request_is_rejected_with_413_before_s3(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()
    s3_config.config["S3_MAX_UPLOAD_BYTES"] = 10
    oversized = b"x" * (storage.MULTIPART_OVERHEAD_BYTES + 11)

    response = upload_attachment(client, task_id, data=oversized)

    assert response.status_code == 413
    assert b"Request too large" in response.data
    assert attachment_count(s3_config) == 0
    assert fake_s3.put_calls == []
    assert fake_s3.get_calls == []
    assert fake_s3.presign_calls == []


@pytest.mark.parametrize(
    ("filename", "content_type"),
    [
        ("malware.exe", "application/octet-stream"),
        ("notes.pdf", "text/plain"),
        ("notes.pdf", "image/png"),
    ],
)
def test_invalid_file_type_is_rejected(
    client, s3_config, create_task, fake_s3, filename, content_type
):
    task_id = create_task()

    response = upload_attachment(
        client,
        task_id,
        filename=filename,
        content_type=content_type,
    )

    assert response.status_code == 400
    assert (
        b"Unsupported file type" in response.data
        or b"file type does not match" in response.data
    )
    assert attachment_count(s3_config) == 0
    assert fake_s3.put_calls == []


def test_upload_without_s3_configuration_returns_clear_error(
    client, app, create_task, fake_s3
):
    task_id = create_task()
    app.config.update(S3_BUCKET_NAME="", AWS_REGION="")

    response = upload_attachment(client, task_id)

    assert response.status_code == 503
    assert b"S3 attachment storage is not configured." in response.data
    assert fake_s3.put_calls == []


def test_download_without_s3_configuration_returns_clear_error(
    client, app, create_task, fake_s3
):
    task_id = create_task()
    add_attachment_metadata(app, task_id)
    app.config.update(S3_BUCKET_NAME="", AWS_REGION="")

    response = client.get(f"/tasks/{task_id}/attachment")

    assert response.status_code == 503
    assert b"S3 attachment storage is not configured." in response.data
    assert fake_s3.presign_calls == []


@pytest.mark.parametrize(
    ("bucket_name", "region"),
    [
        ("test-bucket", ""),
        ("", "us-east-1"),
    ],
)
def test_partial_s3_configuration_returns_clear_error(
    client, app, create_task, fake_s3, bucket_name, region
):
    task_id = create_task()
    add_attachment_metadata(app, task_id)
    app.config.update(
        S3_BUCKET_NAME=bucket_name,
        AWS_REGION=region,
    )

    upload_response = upload_attachment(client, task_id)
    download_response = client.get(f"/tasks/{task_id}/attachment")

    assert upload_response.status_code == 503
    assert b"S3 attachment storage is not configured." in upload_response.data
    assert download_response.status_code == 503
    assert b"S3 attachment storage is not configured." in download_response.data
    assert fake_s3.put_calls == []
    assert fake_s3.get_calls == []
    assert fake_s3.presign_calls == []


@pytest.mark.parametrize(
    ("config_key", "value", "expected_message"),
    [
        (
            "S3_PRESIGN_EXPIRES_SECONDS",
            "not-a-number",
            b"must be a positive integer.",
        ),
        (
            "S3_PRESIGN_EXPIRES_SECONDS",
            "0",
            b"must be a positive integer.",
        ),
        (
            "S3_PRESIGN_EXPIRES_SECONDS",
            "-5",
            b"must be a positive integer.",
        ),
        (
            "S3_PRESIGN_EXPIRES_SECONDS",
            "604801",
            b"must be 604800 seconds or fewer.",
        ),
        (
            "S3_MAX_UPLOAD_BYTES",
            "not-a-number",
            b"must be a positive integer.",
        ),
        (
            "S3_MAX_UPLOAD_BYTES",
            "0",
            b"must be a positive integer.",
        ),
    ],
)
def test_invalid_numeric_s3_configuration_returns_clear_error(
    client, s3_config, create_task, fake_s3, config_key, value, expected_message
):
    task_id = create_task()
    s3_config.config[config_key] = value

    response = upload_attachment(client, task_id)

    assert response.status_code == 503
    assert expected_message in response.data
    assert fake_s3.put_calls == []


def test_attachment_request_limit_defaults_and_malformed_fallback():
    default_limit = (
        storage.DEFAULT_MAX_UPLOAD_BYTES + storage.MULTIPART_OVERHEAD_BYTES
    )
    assert storage.attachment_request_limit(None) == default_limit
    assert storage.attachment_request_limit("") == default_limit
    assert storage.attachment_request_limit("invalid") == default_limit
    assert storage.attachment_request_limit("0") == default_limit
    assert (
        storage.attachment_request_limit("10")
        == 10 + storage.MULTIPART_OVERHEAD_BYTES
    )
    configured_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-only-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "S3_MAX_UPLOAD_BYTES": "10",
        }
    )
    assert (
        configured_app.config["MAX_CONTENT_LENGTH"]
        == 10 + storage.MULTIPART_OVERHEAD_BYTES
    )


def test_s3_upload_failure_does_not_create_metadata(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()
    fake_s3.upload_error = ClientError(
        {"Error": {"Code": "AccessDenied", "Message": "denied"}},
        "PutObject",
    )

    response = upload_attachment(client, task_id)

    assert response.status_code == 503
    assert b"The attachment could not be uploaded." in response.data
    assert attachment_count(s3_config) == 0


@pytest.mark.parametrize("error_factory", [BotoCoreError, NoCredentialsError])
def test_s3_upload_client_error_does_not_create_metadata(
    client, s3_config, create_task, fake_s3, error_factory
):
    task_id = create_task()
    fake_s3.upload_error = error_factory()

    response = upload_attachment(client, task_id)

    assert response.status_code == 503
    assert b"The attachment could not be uploaded." in response.data
    assert attachment_count(s3_config) == 0
    assert fake_s3.put_calls == []


def test_s3_download_failure_returns_clear_error(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()
    assert upload_attachment(client, task_id).status_code == 302
    fake_s3.presign_error = ClientError(
        {"Error": {"Code": "AccessDenied", "Message": "denied"}},
        "GetObject",
    )

    response = client.get(f"/tasks/{task_id}/attachment")

    assert response.status_code == 503
    assert b"The attachment could not be downloaded." in response.data
    assert "Location" not in response.headers


@pytest.mark.parametrize("error_factory", [BotoCoreError, NoCredentialsError])
def test_presign_client_error_returns_clear_error(
    client, s3_config, create_task, fake_s3, error_factory
):
    task_id = create_task()
    assert upload_attachment(client, task_id).status_code == 302
    fake_s3.presign_error = error_factory()

    response = client.get(f"/tasks/{task_id}/attachment")

    assert response.status_code == 503
    assert b"The attachment could not be downloaded." in response.data
    assert "Location" not in response.headers


def test_existing_workflows_and_health_work_without_s3_config(
    client, app, create_task
):
    assert client.get("/health").status_code == 200
    assert client.get("/health").get_json() == {
        "status": "ok",
        "database": "connected",
    }

    task_id = create_task(title="No S3 required")
    assert client.get("/tasks").status_code == 200
    assert client.get(f"/tasks/{task_id}").status_code == 200
    assert client.get(f"/tasks/{task_id}/edit").status_code == 200

    response = client.post(
        "/tasks", data=task_payload(title="Created without S3")
    )
    assert response.status_code == 302


def test_task_deletion_removes_metadata_only(
    client, s3_config, create_task, fake_s3
):
    task_id = create_task()
    assert upload_attachment(client, task_id).status_code == 302

    response = client.post(f"/tasks/{task_id}/delete")

    assert response.status_code == 302
    assert attachment_count(s3_config) == 0
    assert fake_s3.delete_calls == []
    assert fake_s3.delete_version_calls == []
    with s3_config.app_context():
        assert db.session.get(Task, task_id) is None


def test_first_time_upload_commit_failure_leaves_no_metadata_or_orphan_cleanup(
    client, s3_config, create_task, fake_s3, monkeypatch, caplog
):
    task_id = create_task()
    key = f"tasks/{task_id}/attachment"

    def fail_commit():
        raise SQLAlchemyError("simulated database outage")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    caplog.set_level("WARNING")

    response = upload_attachment(client, task_id)

    assert response.status_code == 503
    assert b"The attachment could not be saved." in response.data
    assert len(fake_s3.put_calls) == 1
    assert fake_s3.put_calls[0]["Key"] == key
    assert fake_s3.delete_calls == []
    assert fake_s3.delete_version_calls == []
    assert attachment_count(s3_config) == 0
    assert "may be orphaned" in caplog.text
    with s3_config.app_context():
        assert db.session.get(Task, task_id).attachment is None


def test_replacement_commit_failure_restores_previous_object(
    client, s3_config, create_task, fake_s3, monkeypatch
):
    task_id = create_task()
    key = f"tasks/{task_id}/attachment"
    old_data = b"%PDF-1.4 original"
    new_data = b"%PDF-1.4 replacement"
    assert (
        upload_attachment(
            client,
            task_id,
            data=old_data,
            filename="old.pdf",
        ).status_code
        == 302
    )

    def fail_commit():
        raise SQLAlchemyError("simulated database outage")

    monkeypatch.setattr(db.session, "commit", fail_commit)

    response = upload_attachment(
        client,
        task_id,
        data=new_data,
        filename="new.pdf",
    )

    assert response.status_code == 503
    assert b"The previous attachment was restored." in response.data
    assert fake_s3.get_calls == [{"Bucket": "test-bucket", "Key": key}]
    assert fake_s3.put_attempts_log[-1] == {
        "Bucket": "test-bucket",
        "Key": key,
        "Body": old_data,
        "ContentLength": len(old_data),
        "ContentType": "application/pdf",
    }
    assert fake_s3.objects[("test-bucket", key)] == (
        old_data,
        "application/pdf",
    )
    assert fake_s3.delete_calls == []
    assert fake_s3.delete_version_calls == []
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment is not None
        assert attachment.object_key == key
        assert attachment.original_filename == "old.pdf"
        assert attachment.content_type == "application/pdf"
        assert attachment.size_bytes == len(old_data)


def test_replacement_commit_failure_reports_failed_restoration(
    client, s3_config, create_task, fake_s3, monkeypatch, caplog
):
    task_id = create_task()
    key = f"tasks/{task_id}/attachment"
    old_data = b"%PDF-1.4 original"
    new_data = b"%PDF-1.4 replacement"
    assert (
        upload_attachment(
            client,
            task_id,
            data=old_data,
            filename="old.pdf",
        ).status_code
        == 302
    )
    assert fake_s3.put_attempts == 1
    fake_s3.put_errors_by_attempt[3] = NoCredentialsError()

    def fail_commit():
        raise SQLAlchemyError("simulated database outage")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    caplog.set_level("ERROR")

    response = upload_attachment(
        client,
        task_id,
        data=new_data,
        filename="new.pdf",
    )

    assert response.status_code == 503
    assert b"previous attachment could not be restored" in response.data
    assert b"NoCredentialsError" not in response.data
    assert len(fake_s3.put_attempts_log) == 3
    assert fake_s3.put_calls[-1]["Body"] == new_data
    assert fake_s3.delete_calls == []
    assert fake_s3.delete_version_calls == []
    assert "Failed to restore previous S3 attachment" in caplog.text
    with s3_config.app_context():
        attachment = db.session.get(Task, task_id).attachment
        assert attachment is not None
        assert attachment.original_filename == "old.pdf"
        assert attachment.size_bytes == len(old_data)
