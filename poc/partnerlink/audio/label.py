"""Labeler (spec 01). spaCy NER + regex rules. MUST tag at least PERSON,
LOCATION, TIME, CALLSIGN, PROWORD_FRAME; SHOULD tag VEHICLE, PLATE."""

from __future__ import annotations

from typing import Protocol

from ..models import Label, TranscriptSegment


class Labeler(Protocol):
    def label(self, segments: list[TranscriptSegment]) -> list[Label]:
        ...


class SpacyRuleLabeler:
    def __init__(self, model: str = "en_core_web_sm") -> None:
        self.model = model

    def label(self, segments: list[TranscriptSegment]) -> list[Label]:
        raise NotImplementedError  # build step 3
