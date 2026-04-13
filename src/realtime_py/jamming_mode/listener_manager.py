"""Central trigger fan-out for jamming mode."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from PySide6.QtCore import QObject

TRIGGER_BEAT = "beat"


@dataclass
class _Subscription:
    id: int
    trigger: str
    callback: Callable[..., Any]
    subscription_args: dict[str, Any] = field(default_factory=dict)

class JammingTriggerListenerManager(QObject):
    """Manager for jamming mode listeners."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._next_id = 1
        self._subs: list[_Subscription] = []

    def subscribe(
        self,
        trigger: str,
        callback: Callable[..., Any],
        *,
        subscription_args: dict[str, Any] | None = None,
    ) -> int:
        sid = self._next_id
        self._next_id += 1
        self._subs.append(
            _Subscription(
                id=sid,
                trigger=trigger,
                callback=callback,
                subscription_args=dict(subscription_args or {}),
            ),
        )
        return sid

    def unsubscribe(self, subscription_id: int) -> bool:
        for i, sub in enumerate(self._subs):
            if sub.id == subscription_id:
                self._subs.pop(i)
                return True
        return False

    def clear(self) -> None:
        """Remove all subscriptions."""
        self._subs.clear()

    def emit(self, trigger: str, *args: Any, **kwargs: Any) -> None:
        for sub in list(self._subs):
            if sub.trigger != trigger:
                continue
            merged = {**sub.subscription_args, **kwargs}
            sub.callback(*args, **merged)
