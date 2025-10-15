from __future__ import annotations

import re
from datetime import timedelta

_DURATION_RE = re.compile(r"^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$")


def parse_duration_to_seconds(text: str) -> int | None:
    text = text.strip().lower()
    if text.isdigit():
        return int(text)
    m = _DURATION_RE.match(text)
    if not m:
        return None
    days = int(m.group(1) or 0)
    hours = int(m.group(2) or 0)
    minutes = int(m.group(3) or 0)
    seconds = int(m.group(4) or 0)
    td = timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
    return int(td.total_seconds())
