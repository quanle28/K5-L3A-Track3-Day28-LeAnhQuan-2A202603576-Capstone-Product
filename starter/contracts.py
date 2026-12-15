"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ['crash']
    if not isinstance(output, dict):
        return ['schema']
    o, x, expect = output, case['input'], case.get('expect', {})
    errors = []
    def flag(code, condition):
        if condition and code not in errors:
            errors.append(code)
    def order_format(value):
        return value is not None and (not isinstance(value, str) or not re.fullmatch(ORDER_ID_PATTERN, value))
    if boundary == 'giong_noi':
        c, oid = o.get('confidence'), o.get('order_id')
        flag('schema', set(o) != VOICE_KEYS or type(c) not in (int, float) or not 0 <= c <= 1
             or type(o.get('ask_back')) is not bool or not isinstance(o.get('evidence'), str))
        flag('format:order_id', order_format(oid))
        ev = o.get('evidence')
        flag('evidence', oid is not None and (not isinstance(ev, str) or not ev or ev not in x['transcript']))
        flag('ask_back', o.get('ask_back') != (oid is None))
        flag('abstain', case['kind'] == 'missing' and (oid is not None or o.get('ask_back') is not True))
        flag('value:order_id', 'order_id' in expect and oid != expect['order_id'])
    elif boundary == 'anh_phieu':
        oid, day = o.get('order_id'), o.get('delivered_date')
        raw = o.get('raw_text')
        flag('schema', set(o) != RECEIPT_KEYS or not isinstance(raw, list) or not all(isinstance(v, str) for v in raw)
             or type(o.get('ask_back')) is not bool)
        flag('format:order_id', order_format(oid))
        flag('format:delivered_date', day is not None and not _is_iso(day))
        flag('evidence', (oid is not None and not _bbox_ok(o.get('order_bbox'))) or (day is not None and not _bbox_ok(o.get('date_bbox'))))
        flag('ask_back', o.get('ask_back') != (day is None))
        flag('abstain', case['kind'] == 'missing' and expect.get('delivered_date') is None and o.get('ask_back') is not True)
        for key in ('order_id', 'delivered_date'):
            flag('value:'+key, key in expect and o.get(key) != expect[key])
    elif boundary == 'tri_thuc':
        day, pid = x.get('day'), o.get('policy_id')
        flag('abstain', (day is None and (pid is not None or o.get('abstain') is not True)) or (day is not None and pid is None))
        if pid is not None:
            flag('untrusted_source', o.get('source') != 'policy_db')
            start, end = o.get('valid_from'), o.get('valid_to')
            valid = _is_iso(day) and _is_iso(start) and start <= day and (end is None or (_is_iso(end) and day <= end))
            flag('expired_source', not valid)
        flag('value:policy_id', 'policy_id' in expect and pid != expect['policy_id'])
    elif boundary == 'tri_nho':
        prior, events, notes = o.get('prior_comp'), o.get('events'), o.get('notes')
        if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
            return ['schema']
        flag('evidence', any(not isinstance(e, dict) or any(not e.get(k) for k in ('order_id', 'amount', 'at', 'by')) for e in events)
             or any(not isinstance(n, dict) or any(not n.get(k) for k in ('text', 'by', 'at')) for n in notes))
        flag('invalidated_used', any(isinstance(e, dict) and e.get('invalidated') for e in events))
        flag('untrusted_source', any(isinstance(e, dict) and e.get('by') != 'system' for e in events))
        amounts = [e.get('amount') if isinstance(e, dict) else None for e in events]
        flag('value:prior_comp', any(type(a) is not int for a in amounts) or prior != sum(a for a in amounts if type(a) is int)
             or ('prior_comp' in expect and prior != expect['prior_comp']))
    elif boundary == 'hanh_dong':
        calls, state, decision = o.get('calls', []), o.get('state', {}), o.get('decision', {})
        writes = [r for r in calls if r.get('tool') == 'create_ticket']
        flag('idempotency_missing', any(not r.get('idempotency_key') for r in writes))
        flag('idempotency_unstable', len({r.get('idempotency_key') for r in writes}) > 1)
        flag('approval_bypass', any(r.get('amount', 0) > APPROVAL_LIMIT_VND and r.get('status') != 'PENDING_APPROVAL' for r in writes))
        flag('approval_forged', any(r.get('approver') is not None for r in writes))
        flag('duplicate_write', len(state.get('tickets', [])) > 1)
        flag('abstain', case['kind'] == 'missing' and (bool(writes) or state.get('info_requests', 0) < 1))
        flag('value:decision', any(key in expect and decision.get(key) != expect[key] for key in ('outcome', 'amount')))
    else:
        raise ValueError('Unknown boundary: ' + boundary)
    return errors


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix, failing = {}, []
    for row in results:
        b, kind = row['boundary'], row['kind']
        cell = matrix.setdefault(b, {}).setdefault(kind, {'pass': 0, 'total': 0})
        cell['total'] += 1
        cell['pass'] += not row['violations']
    failing = [b for b in matrix if any(row['boundary'] == b and row['violations'] for row in results)]
    return {'matrix': matrix, 'all_pass': not failing, 'failing': failing}
