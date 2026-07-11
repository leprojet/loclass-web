from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PreviewResult:
    source: str
    line_count: int
    character_count: int


def build_preview(source: str) -> PreviewResult:
    normalized_source = source.strip()

    return PreviewResult(
        source=normalized_source,
        line_count=len(normalized_source.splitlines()),
        character_count=len(normalized_source),
    )
