# 06 — Router and vocal control (feature add A1)

First feature add on the foundation (specs 00–05). It turns the always-on transcript into a **three-intent router** and adds the **to-the-kit** path: the operator invokes a skill by voice and the kit answers audibly. Every later skill (A2 trauma, A3 translation, A4 hunter's mark) plugs into the `Skill` interface defined here.

## Purpose
Classify every transcript segment into one of three intents and dispatch it:
- **to the partner** → messaging (spec 03)
- **to the kit** → a skill (this spec)
- **ambient** → nothing (already logged by the pipeline, spec 02)

…and give skills a uniform way to register, take arguments, hold a hands-free dialogue, and respond by voice + display.

## Data
Consumes: `TranscriptSegment` (spec 01). Produces: a `RouteResult`, and `Response`s rendered to display + TTS. New types (extend the 00 model):

```python
class Intent(Enum):
    TO_PARTNER = "TO_PARTNER"
    TO_KIT = "TO_KIT"
    AMBIENT = "AMBIENT"

@dataclass(frozen=True)
class Command:
    skill: str                 # resolved skill name
    args_text: str             # the utterance after the invocation (e.g. "alpha alpha one one")
    segment: TranscriptSegment

@dataclass(frozen=True)
class Response:
    text: str                  # shown on HUD / console
    speech: Optional[str]      # spoken via TTS; None = silent
    hold_floor: bool = False   # True if the skill now owns subsequent utterances

@dataclass(frozen=True)
class RouteResult:
    intent: Intent
    frame: Optional[Frame] = None        # when TO_PARTNER
    response: Optional[Response] = None  # when TO_KIT
```

## Interface
```python
class Skill(Protocol):
    name: str
    aliases: list[str]                 # incantations, e.g. ["hunter's mark", "mark"]
    def invoke(self, cmd: Command, ctx: "Context") -> Response: ...
    def feed(self, seg: TranscriptSegment, ctx: "Context") -> Optional[Response]: ...
    @property
    def active(self) -> bool: ...      # is this skill holding the floor?

class SkillRegistry:
    def register(self, skill: Skill) -> None: ...
    def resolve(self, utterance: str) -> Optional[tuple[Skill, str]]: ...  # (skill, args_text) or None

class Router:
    def __init__(self, framer: FrameParser, registry: SkillRegistry,
                 invocation: "InvocationConfig", presenter: Presenter): ...
    def route(self, seg: TranscriptSegment) -> RouteResult: ...
```
`Context` carries the link, identity, the presenter, and handles to foundation services a skill may need. `Presenter` (spec 03) renders `Response.text` to the display and speaks `Response.speech`.

## Behavior
- **Classification.** `route` MUST assign every segment exactly one `Intent`. Order of checks: (1) a global **control word** while a skill is active; (2) a **partner frame** (via `FrameParser`, spec 03); (3) a **kit invocation**; (4) input to an **active skill**; else **ambient**.
- **Invocation grammar.** A wake token (default `"cast"`, agency-configurable; a kit callsign may be added) followed by a skill alias, then free-text args: `cast <skill> [args]`. Matching is **anchored + fuzzy** (reuse decisions.md D4): anchor on the wake token, fuzzy-match the alias against the registry, the remainder is `args_text`. It MUST NOT fire on ambient speech that lacks the wake token.
- **Partner messaging is never blocked.** A partner frame routes to messaging even while a skill holds the floor — you can always reach your partner.
- **Skill sessions (hands-free dialogue).** If `invoke` returns `hold_floor=True`, the skill owns subsequent segments: the router sends them to `skill.feed` until the skill releases (returns a `Response` with `hold_floor=False`) or a **control word** (`cancel` / `stop` / `exit`, fuzzy-matched) releases it. A control word MUST release the active skill from any state.
- **Responses.** Every accepted command and every `feed` result MUST render to the display and speak via TTS (stealth HUD-only routing is deferred). A wake token heard with no resolvable skill MUST produce a spoken "unknown command," not silence or a crash.
- **Own-voice gating.** Invocation SHOULD be restricted to the wearer (own-voice detection) so a bystander can't trigger a skill; the demo may use a **push-to-talk** key as the gate instead.
- **Logging unaffected.** The router is a consumer of the transcript, not a gate: the always-on secure log still records everything regardless of intent.
- **Human-in-the-loop.** The router dispatches to a skill; it never takes a decisive action itself. Each skill carries its own guardrails (advisory, drafts-not-sends, etc.).

## Acceptance tests
- `cast hunter's mark on alpha alpha one one` → `TO_KIT`, invokes the hunter's-mark skill with `args_text == "alpha alpha one one"` (a stub skill records the call).
- Ambient speech ("it's cold tonight") over a 2-minute sample → all `AMBIENT`, no skill fired.
- A partner frame ("bravo, this is alpha, moving up, over") → `TO_PARTNER`, even while a stub skill holds the floor.
- Fuzzy: "cast hunters mark" / "cast hunter mark" still resolve to the hunter's-mark skill (within the D4 threshold).
- Unknown skill: "cast nonsense" → a spoken "unknown command" `Response`, no exception.
- Session: a stub skill returning `hold_floor=True` receives "next"/"done" via `feed`; "cancel" releases it; a partner frame during the session still routes to messaging.
- Response path: an accepted command yields a `Response` that the presenter both shows and speaks (TTS call asserted).

## Deferred
Own-voice biometric gating (demo uses push-to-talk); stealth HUD-only response routing (Phase 1); low-power wake-word spotting (hardware phase — the demo runs the full transcript through the router); switching between active skills / concurrency; agency-custom spell lexicons (config-driven, not built out here).

## Resolved (spec review — see decisions.md)
- **Matching reuses D4** (anchored + fuzzy); thresholds shared with the frame parser.
- **Three-intent model** is the demo-MVP decision (2026-12-16): partner / kit / ambient.

## Open questions
- **Wake token:** `"cast"` alone, a kit callsign, or both — and is push-to-talk the demo's own-voice gate?
- **Mid-skill invocation:** does a new `cast X` while a skill is active switch skills, or get rejected with "finish or cancel first"? (Leaning reject for the demo.)
- **Confirmation style:** does every accepted command echo a spoken confirmation, or only skills that need it?
