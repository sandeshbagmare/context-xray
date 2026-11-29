"""Shared destination checks and atomic replacement for local JSON artifacts."""

import json
import stat
import tempfile
from pathlib import Path


def reject_input_destination(source: Path, destination: Path) -> None:
    """Protect source paths and existing file identities, including NTFS streams."""
    if source.resolve() == destination.resolve() or (
        source.exists() and destination.exists() and source.samefile(destination)
    ):
        raise ValueError("Output artifact must not replace an input file")


def validate_output_path(path: Path) -> None:
    """Reject linked output ancestors before making any local artifacts."""
    absolute = path.absolute()
    for component in (*reversed(absolute.parents), absolute):
        name = component.name
        if name and (
            name in {".", ".."}
            or name.endswith((".", " "))
            or any(ord(char) < 32 or char in ':*?<>|"' for char in name)
            or name.split(".", 1)[0].upper()
            in {
                "CON",
                "PRN",
                "AUX",
                "NUL",
                "CLOCK$",
                "CONIN$",
                "CONOUT$",
                *(f"{prefix}{number}" for prefix in ("COM", "LPT") for number in "0123456789¹²³"),
            }
        ):
            raise ValueError("Output path contains an unsafe or reserved component")
        try:
            info = component.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise ValueError("Output paths must not contain links or reparse points")
        if component == absolute and stat.S_ISREG(info.st_mode) and info.st_nlink != 1:
            raise ValueError("Output paths must not refer to multiply linked files")


def validate_json_output(path: Path) -> None:
    """Preflight a JSON destination without creating or replacing anything."""
    if path.suffix.lower() != ".json":
        raise ValueError("JSON output must use a .json extension")
    validate_output_path(path)


def write_json(path: Path, data: object) -> None:
    """Replace a JSON artifact only after complete serialization succeeds."""
    rendered = json.dumps(data, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
    validate_json_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=".xray-",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(rendered)
        validate_json_output(path)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
