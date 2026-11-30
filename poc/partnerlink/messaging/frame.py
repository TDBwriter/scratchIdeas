"""FrameParser (spec 03, decisions.md D4). Anchored + fuzzy proword grammar:
`<addressee>, this is <sender> [<body>] over|out`. Only a frame addressed to the
partner is a send; everything else is ambient (logged only)."""

from __future__ import annotations

from typing import Optional

from ..models import Frame, TranscriptSegment


class FrameParser:
    def __init__(self, sender: str, partner: str) -> None:
        self.sender = sender
        self.partner = partner

    def feed(self, segment: TranscriptSegment) -> Optional[Frame]:
        """Return a Frame when a complete, partner-addressed frame closes on the
        terminator; None otherwise. Case-insensitive, tolerant of ASR noise."""
        raise NotImplementedError  # build step 4
