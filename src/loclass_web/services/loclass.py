from collections.abc import Mapping
from dataclasses import asdict, dataclass, is_dataclass
from pathlib import Path
from shutil import rmtree
from tempfile import TemporaryDirectory, mkdtemp
from typing import Any, cast

from loclass.converter import convert_file, load_document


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


@dataclass(frozen=True, slots=True)
class ExportFormat:
    suffix: str
    media_type: str


@dataclass(frozen=True, slots=True)
class ExportArtifact:
    path: Path
    filename: str
    media_type: str
    directory: Path


EXPORT_FORMATS: dict[str, ExportFormat] = {
    "latex": ExportFormat(
        suffix=".tex",
        media_type="application/x-tex",
    ),
    "odt": ExportFormat(
        suffix=".odt",
        media_type="application/vnd.oasis.opendocument.text",
    ),
}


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
        with TemporaryDirectory(prefix="loclass-web-preview-") as directory:
            source_path = Path(directory) / "document.ldl"
            source_path.write_text(
                normalized_source + "\n",
                encoding="utf-8",
            )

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


def export_document(source: str, backend: str) -> ExportArtifact:
    normalized_source = source.strip()

    if not normalized_source:
        raise ValueError("Kein LDL-Quelltext eingegeben.")

    try:
        export_format = EXPORT_FORMATS[backend]
    except KeyError as error:
        available = ", ".join(sorted(EXPORT_FORMATS))
        raise ValueError(
            f"Unbekanntes Exportformat {backend!r}. Verfügbar: {available}"
        ) from error

    directory = Path(mkdtemp(prefix="loclass-web-export-"))

    try:
        source_path = directory / "document.ldl"
        source_path.write_text(
            normalized_source + "\n",
            encoding="utf-8",
        )

        output_path = directory / f"document{export_format.suffix}"

        result_path = convert_file(
            source_path,
            backend=backend,
            output_path=output_path,
        )

        if not result_path.is_file():
            raise RuntimeError(
                f"Das Backend {backend!r} hat keine Ausgabedatei erzeugt."
            )

        return ExportArtifact(
            path=result_path,
            filename=f"loclass-document{export_format.suffix}",
            media_type=export_format.media_type,
            directory=directory,
        )

    except Exception:
        rmtree(directory, ignore_errors=True)
        raise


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
            f"{name}: {display_value}"
            for name, item in value.items()
            if (display_value := _display_value(item))
        ]
        return ", ".join(parts)

    if isinstance(value, (list, tuple, set)):
        parts = [
            display_value for item in value if (display_value := _display_value(item))
        ]
        return ", ".join(parts)

    return str(value)
