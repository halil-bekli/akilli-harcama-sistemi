import argparse
import re
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROJECT_NAME = "akilli-harcama-sistemi"
VERSION_PATTERN = re.compile(r"\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?")


def build_archive(version: str) -> Path:
    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError("Sürüm biçimi X.Y.Z veya X.Y.Z-etiket olmalıdır.")

    output_directory = PROJECT_ROOT / "dist"
    output_directory.mkdir(exist_ok=True)
    archive_path = output_directory / f"{PROJECT_NAME}-v{version}.zip"

    files = [
        PROJECT_ROOT / "README.md",
        PROJECT_ROOT / "LICENSE",
        PROJECT_ROOT / "requirements.txt",
        PROJECT_ROOT / "app.py",
        PROJECT_ROOT / "run.py",
        PROJECT_ROOT / "data" / ".gitkeep",
        PROJECT_ROOT / "uploads" / ".gitkeep",
    ]
    files.extend((PROJECT_ROOT / "src").rglob("*.py"))
    files.extend((PROJECT_ROOT / "tests").rglob("*.py"))

    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            if "__pycache__" in path.parts:
                continue
            archive.write(path, Path(PROJECT_NAME) / path.relative_to(PROJECT_ROOT))
    return archive_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Proje için kaynak dağıtım ZIP'i oluşturur.")
    parser.add_argument("version", help="Sürüm numarası; ör. 1.0.0")
    args = parser.parse_args()

    archive_path = build_archive(args.version)
    print(f"Dağıtım paketi oluşturuldu: {archive_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
