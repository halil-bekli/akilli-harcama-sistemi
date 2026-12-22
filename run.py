import argparse
import shutil
from pathlib import Path

from src.config.settings import DATABASE_PATH, TESSERACT_COMMAND
from src.database.connection import get_connection, initialize_database
from src.ocr.parser import ReceiptParseError
from src.ocr.reader import OCRReaderError
from src.services.expense_service import process_receipt


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fiş görselini OCR ile okuyup SQLite'a kaydeder."
    )
    parser.add_argument(
        "image",
        type=Path,
        nargs="?",
        help="İşlenecek fiş/fatura görseli",
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=DATABASE_PATH,
        help=f"SQLite dosyası (varsayılan: {DATABASE_PATH})",
    )
    parser.add_argument(
        "--language",
        default="tur+eng",
        help="Tesseract dil kodu (varsayılan: tur+eng)",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    connection = get_connection(args.database)
    try:
        initialize_database(connection)
        if args.image is None:
            print("Uygulama hazır. SQLite veritabanı oluşturuldu.")
            print(f"Veritabanı: {args.database}")
            print("Bir fiş işlemek için şu komutu kullanın:")
            print('python run.py "uploads\\ornek-fis.jpg"')
            return 0

        tesseract_available = (
            Path(TESSERACT_COMMAND).is_file()
            if Path(TESSERACT_COMMAND).is_absolute()
            else shutil.which(TESSERACT_COMMAND) is not None
        )
        if not tesseract_available:
            print(
                "Tesseract bulunamadı. Tesseract'ı kurun veya "
                "src/config/settings.py içindeki yolu güncelleyin."
            )
            return 1

        try:
            expense = process_receipt(args.image, connection, language=args.language)
        except (OCRReaderError, ReceiptParseError) as error:
            print(f"Fiş işlenemedi: {error}")
            return 1
    finally:
        connection.close()

    print(f"Tarih: {expense.expense_date.isoformat()}")
    print(f"Toplam: {expense.total_amount}")
    print(f"Kategori: {expense.category}")
    print(f"Veritabanı: {args.database}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
