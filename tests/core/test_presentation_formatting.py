import pytest

from maintenancetool.presentation import format_bytes, format_path


def test_format_bytes_uses_human_units() -> None:
    assert format_bytes(0) == "0 B"
    assert format_bytes(512) == "512 B"
    assert format_bytes(1536) == "1.50 KB"
    assert format_bytes(5 * 1024 * 1024) == "5.00 MB"


def test_format_bytes_rejects_negative_values() -> None:
    with pytest.raises(ValueError):
        format_bytes(-1)


def test_format_path_defaults_to_full_path() -> None:
    path = "C:\\Users\\Alice\\AppData\\Local\\Vendor\\Cache"
    assert format_path(path, full=True, max_chars=12) == path
    assert "..." in format_path(path, full=False, max_chars=18)
