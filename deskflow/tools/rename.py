"""Pure helpers for previewing safe batch file renames."""

from pathlib import Path


def build_new_name(
    filename: str,
    *,
    find_text: str = "",
    replace_text: str = "",
    prefix: str = "",
    suffix: str = "",
    number_start: int | None = None,
    number_width: int = 2,
    number: int = 0,
) -> str:
    """Build a new filename while keeping its extension unchanged."""
    path = Path(filename)
    stem = path.stem
    extension = path.suffix

    if find_text:
        stem = stem.replace(find_text, replace_text)

    stem = f"{prefix}{stem}{suffix}"
    if number_start is not None:
        stem = f"{stem}_{number_start + number:0{max(1, number_width)}d}"

    return f"{stem}{extension}"


def plan_renames(
    filenames: list[str],
    *,
    find_text: str = "",
    replace_text: str = "",
    prefix: str = "",
    suffix: str = "",
    number_start: int | None = None,
    number_width: int = 2,
) -> list[tuple[str, str]]:
    """Return (old_name, new_name) pairs without touching the filesystem."""
    return [
        (
            name,
            build_new_name(
                name,
                find_text=find_text,
                replace_text=replace_text,
                prefix=prefix,
                suffix=suffix,
                number_start=number_start,
                number_width=number_width,
                number=index,
            ),
        )
        for index, name in enumerate(filenames)
    ]
