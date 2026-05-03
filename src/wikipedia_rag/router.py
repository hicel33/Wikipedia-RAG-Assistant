"""Lightweight query routing: person vs place vs both (keyword heuristics)."""

from __future__ import annotations

import re
from typing import Literal

Route = Literal["person", "place", "both"]

_PLACE_HINTS = (
    "where is",
    "where are",
    "located",
    "location",
    "country",
    "city",
    "landmark",
    "building",
    "mountain",
    "tower",
    "wall",
    "temple",
    "pyramid",
    "canyon",
    "cathedral",
    "mosque",
    "palace",
    "bridge",
    "river",
    "island",
    "desert",
    "valley",
    "place in",
    "famous place",
    "unesco",
    "which place",
    "what is the eiffel",
    "great wall",
    "machu picchu",
)

_PERSON_HINTS = (
    "who is",
    "who was",
    "who were",
    "whose",
    "born",
    "died",
    "nobel",
    "scientist",
    "inventor",
    "painter",
    "writer",
    "composer",
    "footballer",
    "soccer player",
    "athlete",
    "president",
    "compare ",
    "vs ",
    " versus ",
    "which person",
    "famous person",
)


def route_query(question: str) -> Route:
    q = question.strip().lower()
    if not q:
        return "both"

    if "compare" in q or re.search(r"\bvs\.?\b", q) or " versus " in q:
        return "both"

    ph = sum(1 for h in _PERSON_HINTS if h in q)
    pl = sum(1 for h in _PLACE_HINTS if h in q)

    if ph > pl:
        return "person"
    if pl > ph:
        return "place"
    return "both"


def chroma_where_filter(route: Route) -> Literal["person", "place"] | None:
    """None means no metadata filter (search entire collection)."""
    if route == "both":
        return None
    return route
