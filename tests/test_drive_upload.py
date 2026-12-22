from unittest.mock import patch

import drive_upload


def test_drive_service_uses_render_oauth_token_json(monkeypatch):
    credentials = type(
        "CredentialsStub",
        (),
        {"valid": True, "expired": False},
    )()
    monkeypatch.setenv("GOOGLE_DRIVE_TOKEN_JSON", '{"token":"test"}')
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://medicine-app.onrender.com")

    with patch.object(
        drive_upload.Credentials,
        "from_authorized_user_info",
        return_value=credentials,
    ) as load_credentials, patch.object(
        drive_upload,
        "build",
        return_value="drive-service",
    ) as build_service:
        service = drive_upload.get_drive_service()

    assert service == "drive-service"
    load_credentials.assert_called_once_with({"token": "test"}, drive_upload.SCOPES)
    build_service.assert_called_once_with(
        "drive", "v3", credentials=credentials
    )


def test_existing_drive_file_is_updated_with_pdf_bytes(monkeypatch, tmp_path):
    calls = {}
    media = {}
    pdf_path = tmp_path / "prescription.pdf"
    pdf_path.write_bytes(b"%PDF-1.4 test")

    class Request:
        def execute(self):
            return {}

    class Files:
        def update(self, **kwargs):
            calls.update(kwargs)
            return Request()

        def create(self, **kwargs):
            raise AssertionError("An existing Drive file should be updated.")

    class Service:
        def files(self):
            return Files()

    monkeypatch.setattr(drive_upload, "get_drive_service", lambda: Service())
    def fake_media_upload(filename, mimetype, resumable):
        media.update(filename=filename, mimetype=mimetype, resumable=resumable)
        return "pdf-media"

    monkeypatch.setattr(drive_upload, "MediaFileUpload", fake_media_upload)
    drive_url = "https://drive.google.com/file/d/test-file/view"

    result = drive_upload.upload_pdf_to_drive(
        str(pdf_path),
        existing_drive_url=drive_url,
    )

    assert result == drive_url
    assert calls["fileId"] == "test-file"
    assert calls["media_body"] == "pdf-media"
    assert media == {
        "filename": str(pdf_path),
        "mimetype": "application/pdf",
        "resumable": True,
    }
