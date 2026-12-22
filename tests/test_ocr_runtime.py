import app as app_module


def test_easyocr_is_disabled_by_default_on_render(monkeypatch):
    monkeypatch.delenv("ENABLE_EASYOCR", raising=False)
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://example.onrender.com")

    assert app_module.should_enable_easyocr() is False


def test_easyocr_can_be_explicitly_enabled(monkeypatch):
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://example.onrender.com")
    monkeypatch.setenv("ENABLE_EASYOCR", "true")

    assert app_module.should_enable_easyocr() is True


def test_expiry_ocr_uses_tesseract_when_easyocr_is_disabled(monkeypatch):
    image = object()
    monkeypatch.setattr(app_module, "reader", None)
    monkeypatch.setattr(app_module.cv2, "rotate", lambda image, rotation: image)
    monkeypatch.setattr(app_module, "preprocess_for_ocr", lambda value: value)
    monkeypatch.setattr(
        app_module.pytesseract,
        "image_to_string",
        lambda value, config: "EXP 12/2027",
    )

    result = app_module.extract_expiry_with_rotations(image)

    assert result == ("12/2027", "0", "EXP 12/2027")
