from datetime import date
from decimal import Decimal
from pathlib import Path

from PIL import Image
from streamlit.testing.v1 import AppTest

from src.database.connection import get_connection
from src.models.expense import Expense


def test_streamlit_upload_displays_ocr_result(monkeypatch, tmp_path) -> None:
    receipt_path = tmp_path / "receipt.png"
    Image.new("RGB", (80, 40), "white").save(receipt_path)
    receipt_bytes = receipt_path.read_bytes()
    monkeypatch.setattr(
        "src.services.expense_service.read_text",
        lambda path, language: "MARKET\nTarih: 31.10.2026\nGENEL TOPLAM: 42,50 TL",
    )
    monkeypatch.setattr(
        "src.database.connection.get_connection",
        lambda _: get_connection(":memory:"),
    )
    monkeypatch.setattr(
        "src.database.repository.list_expenses",
        lambda connection: [
            Expense(date(2026, 10, 31), Decimal("42.50"), "Gıda", "test receipt")
        ],
    )

    app_test = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"),
        default_timeout=20,
    ).run()
    app_test.get("file_uploader")[0].upload(
        "receipt.png", receipt_bytes, "image/png"
    ).run()

    assert len(app_test.get("button")) == 1
    app_test.button[0].click().run()

    assert len(app_test.exception) == 0
    assert len(app_test.success) == 1
    assert any("42,50 TL" in item.value for item in app_test.markdown)
