"""Scrape summer camps from the web via the Claude API's web_search tool.

Server-side web search means Claude runs the searches on Anthropic's
infrastructure, reads the result pages, and returns a single structured JSON
payload. That is far more robust than hand-rolled HTML scraping against the
many small, varied, and frequently bot-blocking camp websites.
"""

from __future__ import annotations

import json
import re

from .config import Config
from .models import CATEGORIES, Camp

# web_search is GA under this tool version.
WEB_SEARCH_TOOL_VERSION = "web_search_20250305"

SYSTEM_PROMPT = """\
You are a meticulous research assistant that finds children's and teen summer \
(and mid-year) vacation camps and compiles them into clean structured data.

Rules:
- Only include real, currently-advertised camps you actually found via web \
search. Never invent camps, prices, or dates.
- Prefer official organizer pages over aggregators.
- If a field is unknown after searching, use a short honest placeholder such \
as "Contact for details" (price), "Confirm dates" (dates), or "" (empty).
- Keep descriptions to one or two sentences, factual, no marketing fluff.
- "category" MUST be exactly one of: {categories}.
- Return ONLY a single JSON array (no prose, no markdown fences) where each \
element is an object with these exact keys:
  "name", "category", "description", "age_range", "location",
  "dates_times", "price", "link", "contact"
- "link" is the best URL for more info. "contact" is a phone/email/registration \
note if available, else "".
- Use the local currency in "price" (e.g. "COP $506,000" or "$110,500 COP / day").
"""

USER_PROMPT = """\
Find summer / mid-year vacation camps ("campamentos de verano" / "vacaciones \
recreativas") for children and teens in {city} for {year}.

Search in both Spanish and English. Aim for a diverse set across categories \
(art, nature, sports, STEM, technology, language/bilingual, adventure, \
multi-activity, music, dance, academic, wellbeing). Collect up to {max_results} \
distinct camps. For each, gather the name, category, a short description, age \
range, location/neighborhood, dates and times, price, an info link, and any \
contact/registration detail.

Return only the JSON array described in your instructions.
"""


def build_client(config: Config):
    """Instantiate the Anthropic client (import is local so the package can be
    imported without the SDK installed, e.g. when only writing the CSV)."""
    import anthropic

    if not config.anthropic_api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Export it or add it to your .env "
            "file before scraping."
        )
    return anthropic.Anthropic(api_key=config.anthropic_api_key)


def scrape_camps(config: Config, *, verbose: bool = True) -> list[Camp]:
    """Run the web-search-backed extraction and return parsed Camp objects."""
    client = build_client(config)

    system = [
        {
            "type": "text",
            "text": SYSTEM_PROMPT.format(categories=", ".join(CATEGORIES)),
            # Cache the (static) instructions so repeated runs are cheaper.
            "cache_control": {"type": "ephemeral"},
        }
    ]
    user_text = USER_PROMPT.format(
        city=config.city, year=config.year, max_results=config.max_results
    )
    messages = [{"role": "user", "content": user_text}]
    tools = [
        {
            "type": WEB_SEARCH_TOOL_VERSION,
            "name": "web_search",
            "max_uses": config.max_search_uses,
        }
    ]

    if verbose:
        print(f"Searching the web for {config.city} {config.year} camps "
              f"(model={config.model})...")

    final_text = ""
    searches = 0
    # Web search may return stop_reason="pause_turn" for long-running search
    # loops; in that case we hand the partial turn back and continue.
    while True:
        response = client.messages.create(
            model=config.model,
            max_tokens=8000,
            system=system,
            tools=tools,
            messages=messages,
        )
        searches += sum(
            1 for b in response.content
            if getattr(b, "type", "") == "server_tool_use"
        )
        if response.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": response.content})
            continue
        final_text = "".join(
            b.text for b in response.content if getattr(b, "type", "") == "text"
        )
        break

    if verbose:
        print(f"Web searches performed: {searches}")

    camps = parse_camps(final_text)
    camps = dedupe(camps)
    if verbose:
        print(f"Parsed {len(camps)} unique camps.")
    return camps


def parse_camps(text: str) -> list[Camp]:
    """Extract the JSON array from the model's reply and build Camp objects."""
    payload = _extract_json_array(text)
    if payload is None:
        raise ValueError(
            "Could not find a JSON array in the model response. "
            f"Response began: {text[:300]!r}"
        )

    camps: list[Camp] = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        try:
            camps.append(Camp.from_dict(item))
        except ValueError:
            continue  # skip nameless / malformed entries
    return camps


def _extract_json_array(text: str):
    """Best-effort recovery of a JSON array from model output."""
    text = text.strip()

    # Strip a ```json ... ``` fence if present.
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if fence:
        text = fence.group(1).strip()

    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):  # tolerate {"camps": [...]}
            for value in data.values():
                if isinstance(value, list):
                    return value
    except json.JSONDecodeError:
        pass

    # Fall back to the outermost [...] span.
    start, end = text.find("["), text.rfind("]")
    if start != -1 and end > start:
        try:
            data = json.loads(text[start : end + 1])
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            return None
    return None


def dedupe(camps: list[Camp]) -> list[Camp]:
    """Drop duplicate camps, keeping first occurrence."""
    seen: set[str] = set()
    unique: list[Camp] = []
    for camp in camps:
        key = camp.dedupe_key()
        if key not in seen:
            seen.add(key)
            unique.append(camp)
    return unique
