"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95)
                  for m in _WRITTEN.finditer(transcript)]
    low = transcript.lower()
    for prefix in re.finditer(r'đê\s+hát', low):
        digits = []
        end = prefix.end()
        for token in re.finditer(r'[^\s,.!?]+', low[prefix.end():]):
            tok = token.group(0)
            if tok in FILLERS:
                continue
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end = prefix.end() + token.end()
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            candidates.append((prefix.start(), 'DH-' + ''.join(digits), transcript[prefix.start():end], 0.8))
    if candidates:
        _, oid, evidence, confidence = max(candidates, key=lambda c: c[0])
        out.update(order_id=oid, confidence=confidence, evidence=evidence, ask_back=False)
    return out
