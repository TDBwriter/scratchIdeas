"""Router + vocal control (spec 06, feature add A1).

Classifies every transcript segment into one intent and dispatches it:
  control word (while a skill is active) → release the active skill
  partner frame                          → messaging (never blocked)
  kit invocation (cast <skill> [args])   → a skill
  input to an active skill               → skill.feed
  else                                   → ambient (logged only)
"""

from __future__ import annotations

from dataclasses import dataclass

from ..messaging.frame import FrameParser
from ..messaging.present import Presenter
from ..models import RouteResult, TranscriptSegment
from ..skills.base import SkillRegistry


@dataclass
class InvocationConfig:
    wake_tokens: tuple[str, ...] = ("cast",)
    control_words: tuple[str, ...] = ("cancel", "stop", "exit")


class Router:
    def __init__(
        self,
        framer: FrameParser,
        registry: SkillRegistry,
        invocation: InvocationConfig,
        presenter: Presenter,
    ) -> None:
        self.framer = framer
        self.registry = registry
        self.invocation = invocation
        self.presenter = presenter
        self._active = None  # the skill holding the floor, if any

    def route(self, seg: TranscriptSegment) -> RouteResult:
        """Return the intent and payload for one transcript segment. Partner
        frames route out even while a skill is active; accepted kit commands and
        feed results render to the presenter (show + speak)."""
        raise NotImplementedError  # A1 build
