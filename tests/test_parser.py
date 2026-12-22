import pytest
from datetime import date
from decimal import Decimal

from src.ocr.parser import ReceiptParseError, parse_receipt


def test_parse_receipt_extracts_expense_fields() -> None:
    expense = parse_receipt(
        "MIGROS MARKET\nTarih: 31.10.2026\nGENEL TOPLAM: 1.234,56 TL"
    )

    assert expense.expense_date == date(2026, 10, 31)
    assert expense.total_amount == Decimal("1234.56")
    assert expense.category == "Gıda"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "boş"),
        ("GENEL TOPLAM: 12,50 TL", "tarih"),
        ("Tarih: 31.10.2026", "toplam"),
        ("Tarih: 31.02.2026\nTOPLAM: 12,50 TL", "tarih"),
    ],
)
def test_parse_receipt_reports_missing_or_invalid_fields(
    text: str, message: str
) -> None:
    with pytest.raises(ReceiptParseError, match=message):
        parse_receipt(text)


def test_parse_receipt_uses_other_for_unknown_merchant() -> None:
    expense = parse_receipt("Bilinmeyen Dükkan\nTarih: 2026-10-31\nTOPLAM: 12.50")

    assert expense.category == "Diğer"
