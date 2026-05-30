"""Data model for a summer camp and the spreadsheet schema."""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any

# Canonical category buckets. The scraper normalises whatever the source says
# into one of these so the sheet stays filterable. "Other" is the catch-all.
CATEGORIES = [
    "Art",
    "Nature",
    "Sports",
    "STEM",
    "Technology",
    "Language",
    "Adventure",
    "Multi-activity",
    "Wellbeing",
    "Academic",
    "Music",
    "Dance",
    "Other",
]

# Ordered (attribute_name, column_header) pairs. This single list drives both
# the CSV/Sheet header row and the order of values written for each camp, so
# the seeded sample and live scrapes always share an identical layout.
COLUMNS: list[tuple[str, str]] = [
    ("name", "Name"),
    ("category", "Category"),
    ("description", "Short Description"),
    ("age_range", "Age Range"),
    ("location", "Location"),
    ("dates_times", "Dates / Times"),
    ("price", "Price"),
    ("link", "More Info (Link)"),
    ("contact", "Contact"),
]

HEADERS = [header for _, header in COLUMNS]


@dataclass
class Camp:
    """A single summer-camp offering."""

    name: str
    category: str = "Other"
    description: str = ""
    age_range: str = ""
    location: str = ""
    dates_times: str = ""
    price: str = ""
    link: str = ""
    contact: str = ""

    def __post_init__(self) -> None:
        # Trim every string field and normalise the category bucket.
        for f in fields(self):
            value = getattr(self, f.name)
            if isinstance(value, str):
                setattr(self, f.name, value.strip())
        self.category = normalize_category(self.category)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Camp":
        """Build a Camp from a loosely-keyed dict (e.g. model JSON output)."""
        valid = {f.name for f in fields(cls)}
        # Accept a few common aliases the model might emit.
        aliases = {
            "short_description": "description",
            "desc": "description",
            "ages": "age_range",
            "age": "age_range",
            "dates": "dates_times",
            "schedule": "dates_times",
            "times": "dates_times",
            "url": "link",
            "website": "link",
            "more_info": "link",
            "cost": "price",
        }
        cleaned: dict[str, Any] = {}
        for key, value in data.items():
            key = aliases.get(key, key)
            if key in valid and value is not None:
                cleaned[key] = str(value)
        if not cleaned.get("name"):
            raise ValueError("camp record is missing a name")
        return cls(**cleaned)

    def to_row(self) -> list[str]:
        """Return cell values in the canonical column order."""
        return [getattr(self, attr) for attr, _ in COLUMNS]

    def dedupe_key(self) -> str:
        """Identity used to avoid writing the same camp twice."""
        return f"{self.name.casefold()}|{self.link.casefold()}"


def normalize_category(raw: str) -> str:
    """Map a free-text category onto one of the canonical CATEGORIES."""
    if not raw:
        return "Other"
    text = raw.strip().casefold()

    # Direct hit on a canonical value.
    for cat in CATEGORIES:
        if text == cat.casefold():
            return cat

    # Keyword heuristics for messy real-world labels.
    keyword_map: list[tuple[tuple[str, ...], str]] = [
        (("art", "arte", "craft", "manualidad", "creativ"), "Art"),
        (("natur", "outdoor", "eco", "huerta", "garden", "environment"), "Nature"),
        (("sport", "deporte", "swim", "natación", "natacion", "soccer", "fútbol", "futbol"), "Sports"),
        (("stem", "steam", "robot", "science", "ciencia", "engineer"), "STEM"),
        (("tech", "coding", "code", "program", "drone", "digital"), "Technology"),
        (("english", "inglés", "ingles", "language", "idioma", "bilingü", "bilingu", "spanish", "español"), "Language"),
        (("adventure", "aventura", "trek", "camp out", "overnight", "expedi"), "Adventure"),
        (("multi", "varias", "general", "recreativ"), "Multi-activity"),
        (("wellbe", "mindful", "emotion", "socio", "bienestar", "yoga"), "Wellbeing"),
        (("academ", "math", "matemát", "reading", "tutor", "school"), "Academic"),
        (("music", "música", "musica"), "Music"),
        (("dance", "danza", "baile"), "Dance"),
    ]
    for keywords, cat in keyword_map:
        if any(kw in text for kw in keywords):
            return cat
    return "Other"
