import sqlite3
import tempfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import pandas as pd
import streamlit as st

from src.config.settings import DATABASE_PATH
from src.database.connection import get_connection, initialize_database
from src.database.repository import list_expenses
from src.ocr.parser import ReceiptParseError
from src.ocr.reader import OCRReaderError
from src.services.expense_service import process_receipt


st.set_page_config(
    page_title="Akıllı Harcama Yönetimi",
    page_icon="🧾",
    layout="wide",
)


def format_currency(amount: Decimal) -> str:
    return f"{amount:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".") + " TL"


def main() -> None:
    st.title("🧾 Akıllı Harcama ve Fiş Yönetimi")
    st.write(
        "Fiş veya fatura görselinizi yükleyin. Tarih, toplam tutar ve kategori "
        "OCR ile çıkarılıp SQLite'a otomatik kaydedilir."
    )

    uploaded_file = st.file_uploader(
        "Fiş/fatura görseli",
        type=["jpg", "jpeg", "png", "tif", "tiff", "bmp"],
        help="Desteklenen biçimler: JPG, PNG, TIFF ve BMP.",
    )

    if uploaded_file is not None:
        image_bytes = uploaded_file.getvalue()
        st.image(image_bytes, caption=uploaded_file.name, width="stretch")
        if st.button("Fişi oku ve kaydet", type="primary"):
            suffix = Path(uploaded_file.name).suffix.lower()
            temporary_path: Path | None = None
            try:
                with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as image_file:
                    image_file.write(image_bytes)
                    temporary_path = Path(image_file.name)

                connection = get_connection(DATABASE_PATH)
                try:
                    initialize_database(connection)
                    expense = process_receipt(temporary_path, connection)
                finally:
                    connection.close()

                st.session_state["last_processed_expense"] = expense
                st.success("Fiş okundu ve harcama veritabanına kaydedildi.")
            except (OCRReaderError, ReceiptParseError) as error:
                st.error(f"Fiş işlenemedi: {error}")
            except sqlite3.Error as error:
                st.error(f"Veritabanına kayıt yapılamadı: {error}")
            finally:
                if temporary_path is not None:
                    temporary_path.unlink(missing_ok=True)

    last_expense = st.session_state.get("last_processed_expense")
    if last_expense is not None:
        with st.expander("Son OCR sonucu"):
            st.write(f"**Tarih:** {last_expense.expense_date:%d.%m.%Y}")
            st.write(f"**Toplam:** {format_currency(last_expense.total_amount)}")
            st.write(f"**Kategori:** {last_expense.category}")

    connection = get_connection(DATABASE_PATH)
    try:
        initialize_database(connection)
        expenses = list_expenses(connection)
    finally:
        connection.close()

    st.subheader("Harcama özeti")
    if not expenses:
        st.info("Henüz harcama kaydı yok. Başlamak için bir fiş görseli yükleyin.")
        return

    total = sum((expense.total_amount for expense in expenses), Decimal("0.00"))
    category_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    monthly_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for expense in expenses:
        category_totals[expense.category] += expense.total_amount
        month = expense.expense_date.strftime("%Y-%m")
        monthly_totals[month] += expense.total_amount

    top_category = max(category_totals, key=category_totals.get)
    total_column, count_column, category_column = st.columns(3)
    total_column.metric("Toplam harcama", format_currency(total))
    count_column.metric("Fiş sayısı", len(expenses))
    category_column.metric("En yüksek kategori", top_category)

    chart_column, month_column = st.columns(2)
    with chart_column:
        st.subheader("Kategoriye göre harcama")
        category_chart = pd.DataFrame(
            {"Harcama (TL)": [float(value) for value in category_totals.values()]},
            index=list(category_totals.keys()),
        )
        st.bar_chart(category_chart)

    with month_column:
        st.subheader("Aylık harcama")
        monthly_chart = pd.DataFrame(
            {"Harcama (TL)": [float(value) for value in monthly_totals.values()]},
            index=list(monthly_totals.keys()),
        )
        st.line_chart(monthly_chart)

    st.subheader("Kayıtlı fişler")
    expense_table = pd.DataFrame(
        [
            {
                "Tarih": expense.expense_date.strftime("%d.%m.%Y"),
                "Toplam (TL)": format_currency(expense.total_amount),
                "Kategori": expense.category,
            }
            for expense in expenses
        ]
    )
    st.dataframe(expense_table, width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
