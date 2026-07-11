from collections.abc import Mapping
from dataclasses import asdict, dataclass, is_dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, cast

from loclass.converter import load_document


@dataclass(frozen=True, slots=True)
class ElementPreview:
    kind: str
    details: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class PreviewResult:
    source: str
    line_count: int
    character_count: int
    metadata: tuple[tuple[str, str], ...]
    elements: tuple[ElementPreview, ...]
    error: str | None = None


def build_preview(source: str) -> PreviewResult:
    normalized_source = source.strip()

    if not normalized_source:
        return PreviewResult(
            source="",
            line_count=0,
            character_count=0,
            metadata=(),
            elements=(),
            error="Kein LDL-Quelltext eingegeben.",
        )

    try:
        with TemporaryDirectory(prefix="loclass-web-") as directory:
            source_path = Path(directory) / "document.ldl"
            source_path.write_text(normalized_source, encoding="utf-8")

            document = load_document(source_path)

    except Exception as error:  # noqa: BLE001
        return PreviewResult(
            source=normalized_source,
            line_count=len(normalized_source.splitlines()),
            character_count=len(normalized_source),
            metadata=(),
            elements=(),
            error=str(error),
        )

    metadata = _object_details(document.metadata)

    elements = tuple(
        ElementPreview(
            kind=type(element).__name__,
            details=_object_details(element),
        )
        for element in document.elements
    )

    return PreviewResult(
        source=normalized_source,
        line_count=len(normalized_source.splitlines()),
        character_count=len(normalized_source),
        metadata=metadata,
        elements=elements,
    )


def _object_details(value: object) -> tuple[tuple[str, str], ...]:
    mapping = _object_mapping(value)

    return tuple(
        (name, display_value)
        for name, item in mapping.items()
        if (display_value := _display_value(item))
    )


def _object_mapping(value: object) -> dict[str, object]:
    if is_dataclass(value) and not isinstance(value, type):
        return cast(
            dict[str, object],
            asdict(cast(Any, value)),
        )

    if isinstance(value, Mapping):
        return {str(name): item for name, item in value.items()}

    return {"value": value}


def _display_value(value: object) -> str:
    if value is None:
        return ""

    if isinstance(value, bool):
        return "ja" if value else "nein"

    if isinstance(value, Path):
        return str(value)

    if isinstance(value, Mapping):
        parts = [
            f"{name}: {_display_value(item)}"
            for name, item in value.items()
            if _display_value(item)
        ]
        return ", ".join(parts)

    if isinstance(value, (list, tuple, set)):
        parts = [_display_value(item) for item in value if _display_value(item)]
        return ", ".join(parts)

    return str(value)
