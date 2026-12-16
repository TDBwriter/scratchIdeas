"""Spec 06 (A1) acceptance. Red until Router + SkillRegistry.resolve are built."""

from typing import Optional

from partnerlink.messaging.frame import FrameParser
from partnerlink.models import Command, Intent, Response, TranscriptSegment
from partnerlink.routing.router import InvocationConfig, Router
from partnerlink.skills.base import Context, SkillRegistry


def seg(text: str) -> TranscriptSegment:
    return TranscriptSegment(chunk_seq=0, start_time=0.0, end_time=2.0, text=text, speaker=None, confidence=0.9)


class StubSkill:
    def __init__(self, name="hunter's mark", aliases=None, hold=False):
        self.name = name
        self.aliases = aliases or ["hunter's mark", "mark"]
        self.calls: list[str] = []
        self.fed: list[str] = []
        self._hold = hold
        self._active = False

    def invoke(self, cmd: Command, ctx: Context) -> Response:
        self.calls.append(cmd.args_text)
        self._active = self._hold
        return Response(text=f"marked {cmd.args_text}", speech=f"marked {cmd.args_text}", hold_floor=self._hold)

    def feed(self, s: TranscriptSegment, ctx: Context) -> Optional[Response]:
        self.fed.append(s.text)
        if "done" in s.text.lower():
            self._active = False
            return Response(text="done", speech="done", hold_floor=False)
        return Response(text="next", speech="next", hold_floor=True)

    @property
    def active(self) -> bool:
        return self._active


class RecordingPresenter:
    def __init__(self):
        self.shown: list = []
        self.spoken: list = []

    def show(self, msg) -> None:
        self.shown.append(msg)

    def speak(self, msg) -> None:
        self.spoken.append(msg)


def make_router(skill=None):
    reg = SkillRegistry()
    if skill is not None:
        reg.register(skill)
    pres = RecordingPresenter()
    return Router(FrameParser(sender="Alpha", partner="Bravo"), reg, InvocationConfig(), pres), pres


def test_invoke_routes_to_kit():
    skill = StubSkill()
    r, _ = make_router(skill)
    res = r.route(seg("cast hunter's mark on alpha alpha one one"))
    assert res.intent == Intent.TO_KIT
    # the "on" connector may or may not be stripped — accept either
    assert skill.calls and skill.calls[0].endswith("alpha alpha one one")


def test_ambient():
    r, _ = make_router(StubSkill())
    assert r.route(seg("it's cold tonight")).intent == Intent.AMBIENT


def test_partner_frame_routes_out():
    r, _ = make_router(StubSkill())
    assert r.route(seg("bravo, this is alpha, moving up, over")).intent == Intent.TO_PARTNER


def test_fuzzy_resolves():
    r, _ = make_router(StubSkill())
    assert r.route(seg("cast hunters mark now")).intent == Intent.TO_KIT


def test_unknown_skill_speaks():
    r, _ = make_router(StubSkill())
    res = r.route(seg("cast nonsense"))
    assert res.intent == Intent.TO_KIT
    assert res.response is not None and "unknown" in res.response.text.lower()


def test_session_hold_and_cancel():
    skill = StubSkill(hold=True)
    r, _ = make_router(skill)
    r.route(seg("cast hunter's mark on target"))        # holds the floor
    r.route(seg("next step"))                            # -> feed
    assert skill.fed
    # partner messaging is never blocked by an active skill
    assert r.route(seg("bravo, this is alpha, status, over")).intent == Intent.TO_PARTNER
    r.route(seg("cancel"))                               # control word releases it
    assert not skill.active


def test_response_rendered():
    r, pres = make_router(StubSkill())
    r.route(seg("cast hunter's mark on x"))
    assert pres.shown and pres.spoken
