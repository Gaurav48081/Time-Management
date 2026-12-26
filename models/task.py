# ─────────────────────────────────────────────────────────
# models/task.py — Lightweight data model for a Task entry
# ─────────────────────────────────────────────────────────

from dataclasses import dataclass, field
from datetime import date as _date


@dataclass
class Task:
    """Represents a single time-tracking entry."""

    id: int = 0
    name: str = ""
    category: str = ""
    duration_minutes: int = 0
    date: _date = field(default_factory=_date.today)
    is_productive: bool = True
    notes: str = ""

    @property
    def duration_hours(self) -> float:
        """Return duration in fractional hours."""
        return round(self.duration_minutes / 60, 2)

    @property
    def productive_label(self) -> str:
        return "Productive" if self.is_productive else "Unproductive"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "duration_minutes": self.duration_minutes,
            "date": self.date,
            "is_productive": self.is_productive,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Task":
        return cls(
            id=d.get("id", 0),
            name=d.get("name", ""),
            category=d.get("category", ""),
            duration_minutes=d.get("duration_minutes", 0),
            date=d.get("date", _date.today()),
            is_productive=bool(d.get("is_productive", True)),
            notes=d.get("notes", ""),
        )
