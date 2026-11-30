"""Presenter (spec 03). Show a message (console/HUD stub) and speak it (Piper).
In the MVP both run on receipt (stealth delivery deferred)."""

from __future__ import annotations

from typing import Protocol

from ..models import Message


class Presenter(Protocol):
    def show(self, msg: Message) -> None:
        ...

    def speak(self, msg: Message) -> None:
        ...


class ConsolePresenter:
    """Prints to stdout (HUD stub) and speaks via Piper."""

    def __init__(self, speak_enabled: bool = True) -> None:
        self.speak_enabled = speak_enabled

    def show(self, msg: Message) -> None:
        raise NotImplementedError  # build step 5

    def speak(self, msg: Message) -> None:
        raise NotImplementedError  # build step 5
