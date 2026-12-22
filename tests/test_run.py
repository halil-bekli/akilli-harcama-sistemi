import run


def test_cli_without_image_initializes_database(tmp_path, monkeypatch, capsys) -> None:
    database_path = tmp_path / "nested" / "expenses.sqlite"
    monkeypatch.setattr(run, "DATABASE_PATH", database_path)
    monkeypatch.setattr("sys.argv", ["run.py"])

    assert run.main() == 0
    assert database_path.is_file()
    assert "Uygulama hazır" in capsys.readouterr().out


def test_cli_reports_receipt_processing_errors(
    tmp_path, monkeypatch, capsys
) -> None:
    database_path = tmp_path / "expenses.sqlite"
    tesseract_path = tmp_path / "tesseract.exe"
    tesseract_path.touch()
    monkeypatch.setattr(run, "DATABASE_PATH", database_path)
    monkeypatch.setattr(run, "TESSERACT_COMMAND", str(tesseract_path))
    monkeypatch.setattr("sys.argv", ["run.py", str(tmp_path / "missing.png")])

    assert run.main() == 1
    assert "bulunamadı" in capsys.readouterr().out
