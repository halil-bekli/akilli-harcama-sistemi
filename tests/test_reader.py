from PIL import Image
import pytest

from src.ocr.reader import OCRReaderError, read_text


def test_read_text_reports_missing_image(tmp_path) -> None:
    with pytest.raises(OCRReaderError, match="bulunamadı"):
        read_text(tmp_path / "missing.png")


def test_read_text_reports_invalid_image(tmp_path) -> None:
    image_path = tmp_path / "invalid.png"
    image_path.write_text("not an image", encoding="utf-8")

    with pytest.raises(OCRReaderError, match="OCR işlemi başarısız"):
        read_text(image_path)


def test_read_text_calls_ocr_and_closes_image(tmp_path, monkeypatch) -> None:
    image_path = tmp_path / "receipt.png"
    Image.new("RGB", (20, 20), "white").save(image_path)
    observed = {}

    def fake_image_to_string(image, lang):
        observed["lang"] = lang
        observed["image"] = image
        return "GENEL TOPLAM: 12,50 TL"

    monkeypatch.setattr(
        "src.ocr.reader.pytesseract.image_to_string", fake_image_to_string
    )

    assert read_text(image_path) == "GENEL TOPLAM: 12,50 TL"
    assert observed["lang"] == "tur+eng"
    assert observed["image"].fp is None


def test_read_text_rejects_empty_ocr_result(tmp_path, monkeypatch) -> None:
    image_path = tmp_path / "receipt.png"
    Image.new("RGB", (20, 20), "white").save(image_path)
    monkeypatch.setattr("src.ocr.reader.pytesseract.image_to_string", lambda *a, **k: " ")

    with pytest.raises(OCRReaderError, match="okunabilir metin"):
        read_text(image_path)
