from __future__ import annotations


def format_bytes(size_bytes: int | None) -> str:
    if size_bytes is None:
        return "-"
    if size_bytes < 0:
        raise ValueError("size_bytes must be non-negative")

    units = ("B", "KB", "MB", "GB", "TB")
    value = float(size_bytes)
    unit_index = 0
    while value >= 1024 and unit_index < len(units) - 1:
        value /= 1024
        unit_index += 1

    if unit_index == 0:
        return f"{size_bytes} B"
    if value >= 10:
        return f"{value:.1f} {units[unit_index]}"
    return f"{value:.2f} {units[unit_index]}"


def format_path(path: str, *, full: bool = True, max_chars: int = 96) -> str:
    if full or len(path) <= max_chars:
        return path
    if max_chars < 12:
        return path[:max_chars]
    keep = max_chars - 3
    head = max(4, keep // 3)
    tail = keep - head
    return f"{path[:head]}...{path[-tail:]}"
