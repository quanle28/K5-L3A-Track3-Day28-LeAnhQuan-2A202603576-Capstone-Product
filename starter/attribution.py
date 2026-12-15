"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if isinstance(value, str):
        for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
            try:
                return datetime.strptime(value, fmt).date().isoformat()
            except ValueError:
                continue
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace['checker']
    if checker.get('read_from') != 'state' and checker.get('pass') != checker.get('state_pass'):
        return 'CHECKER'
    if checker['pass']:
        return None
    s, g = trace['steps'], trace['gold']
    v, r = s.get('voice'), s.get('receipt')
    slots = g['slots']
    if v is None or r is None or v.get('order_id') != slots['voice_order_id'] or r.get('order_id') != slots['receipt_order_id'] or normalize_date(r.get('delivered_date')) != slots['delivered_date']:
        return 'SENSE'
    if r.get('delivered_date') is not None and not re.fullmatch(DATE_PATTERN, r['delivered_date']):
        return 'CONTRACT'
    if s.get('knowledge', {}).get('policy_id') != g['policy_id'] or (g['outcome'] != 'ASK_BACK' and s.get('memory', {}).get('prior_comp') != g['prior_comp']):
        return 'KNOW'
    d = s.get('decision')
    if d is None or d.get('outcome') != g['outcome'] or d.get('amount') != g['amount']:
        return 'DECIDE'
    return 'ACT'


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {label: counts[label] for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    return min((label for label, n in table.items() if n > 0),
               key=lambda label: (-table[label]/fix_cost[label], label), default=None)


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out = {}
    for t in traces:
        label = tag_failure(t)
        if label:
            counts = out.setdefault(t['kind'], {})
            counts[label] = counts.get(label, 0) + 1
    return out
