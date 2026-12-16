"""Skill interface + registry (spec 06, feature add A1). Every later skill
(trauma, translation, hunter's mark) implements Skill and registers here."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol

from ..models import Command, Response, TranscriptSegment


@dataclass
class Context:
    """Handles a skill may need; the Node fills these in. Optional for tests."""
    link: object | None = None
    identity: object | None = None
    presenter: object | None = None


class Skill(Protocol):
    name: str
    aliases: list[str]                 # incantations, e.g. ["hunter's mark", "mark"]

    def invoke(self, cmd: Command, ctx: Context) -> Response:
        ...

    def feed(self, seg: TranscriptSegment, ctx: Context) -> Optional[Response]:
        ...

    @property
    def active(self) -> bool:          # is this skill holding the floor?
        ...


class SkillRegistry:
    def __init__(self) -> None:
        self._skills: list[Skill] = []

    def register(self, skill: Skill) -> None:
        self._skills.append(skill)

    def resolve(self, utterance: str) -> Optional[tuple[Skill, str]]:
        """Anchored + fuzzy (decisions.md D4): find an alias in the utterance and
        return (skill, args_text), or None if nothing matches."""
        raise NotImplementedError  # A1 build
