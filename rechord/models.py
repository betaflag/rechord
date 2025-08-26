"""Data models for guitar tabs."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TabMetadata:
    """Metadata for a guitar tab."""

    title: str
    artist: str
    album: Optional[str] = None
    year: Optional[int] = None
    tuning: str = "E A D G B E"
    capo: int = 0
    difficulty: str = "intermediate"
    genre: Optional[str] = None
    tempo: Optional[int] = None
    time_signature: str = "4/4"
    key: Optional[str] = None
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert metadata to dictionary."""
        data = {
            "title": self.title,
            "artist": self.artist,
            "tuning": self.tuning,
            "capo": self.capo,
            "difficulty": self.difficulty,
            "time_signature": self.time_signature,
            "tags": self.tags,
        }

        if self.album:
            data["album"] = self.album
        if self.year:
            data["year"] = self.year
        if self.genre:
            data["genre"] = self.genre
        if self.tempo:
            data["tempo"] = self.tempo
        if self.key:
            data["key"] = self.key

        return data

    @classmethod
    def from_dict(cls, data: dict) -> "TabMetadata":
        """Create metadata from dictionary."""
        return cls(
            title=data.get("title", "Untitled"),
            artist=data.get("artist", "Unknown"),
            album=data.get("album"),
            year=data.get("year"),
            tuning=data.get("tuning", "E A D G B E"),
            capo=data.get("capo", 0),
            difficulty=data.get("difficulty", "intermediate"),
            genre=data.get("genre"),
            tempo=data.get("tempo"),
            time_signature=data.get("time_signature", "4/4"),
            key=data.get("key"),
            tags=data.get("tags", []),
        )


@dataclass
class GuitarTab:
    """Complete guitar tab with metadata and content."""

    metadata: TabMetadata
    body: str = ""

    def to_markdown(self) -> str:
        """Convert tab to markdown format."""
        lines = []

        lines.append("---")
        for key, value in self.metadata.to_dict().items():
            if isinstance(value, list):
                lines.append(f"{key}: {value}")
            elif isinstance(value, str) and " " in value:
                lines.append(f'{key}: "{value}"')
            else:
                lines.append(f"{key}: {value}")
        lines.append("---")
        lines.append("")

        if self.body:
            lines.append(self.body)
            lines.append("")

        return "\n".join(lines).strip()
