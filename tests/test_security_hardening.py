from io import BytesIO

from werkzeug.datastructures import FileStorage

from app.rate_limit import consume_rate_limit
from app.storage import AttachmentValidationError, validate_attachment_upload


def test_database_rate_limit_allows_limit_then_blocks(app):
    with app.app_context():
        for _ in range(3):
            assert consume_rate_limit("test", "student-1", 3, 60)
        assert not consume_rate_limit("test", "student-1", 3, 60)


def test_database_rate_limit_isolates_identities(app):
    with app.app_context():
        assert consume_rate_limit("test", "student-1", 1, 60)
        assert consume_rate_limit("test", "student-2", 1, 60)


def test_attachment_rejects_pdf_extension_with_wrong_content():
    upload = FileStorage(
        stream=BytesIO(b"this is not a PDF"),
        filename="notes.pdf",
        content_type="application/pdf",
    )
    try:
        validate_attachment_upload(upload, 1024)
    except AttachmentValidationError as error:
        assert "contents do not match" in str(error)
    else:
        raise AssertionError("Mismatched file content should be rejected")


def test_attachment_accepts_pdf_signature():
    upload = FileStorage(
        stream=BytesIO(b"%PDF-1.7\nexample"),
        filename="notes.pdf",
        content_type="application/pdf",
    )
    data, filename, content_type = validate_attachment_upload(upload, 1024)
    assert data.startswith(b"%PDF-")
    assert filename == "notes.pdf"
    assert content_type == "application/pdf"
