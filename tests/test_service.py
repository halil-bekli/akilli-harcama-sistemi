from datetime import date
from decimal import Decimal

from src.database.connection import get_connection, initialize_database
from src.database.repository import list_expenses
from src.models.expense import Expense
from src.services.expense_service import process_receipt


def test_process_receipt_parses_and_persists_ocr_text(tmp_path, monkeypatch) -> None:
    image_path = tmp_path / "receipt.png"
    image_path.touch()
    connection = get_connection(":memory:")
    initialize_database(connection)
    monkeypatch.setattr(
        "src.services.expense_service.read_text",
        lambda path, language: "MARKET\nTarih: 31.10.2026\nGENEL TOPLAM: 42,50 TL",
    )

    expense = process_receipt(image_path, connection)

    assert expense == Expense(
        date(2026, 10, 31),
        Decimal("42.50"),
        "Gıda",
        "MARKET\nTarih: 31.10.2026\nGENEL TOPLAM: 42,50 TL",
    )
    assert list_expenses(connection) == [expense]
    connection.close()
