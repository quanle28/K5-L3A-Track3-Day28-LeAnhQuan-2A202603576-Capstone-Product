"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    applicable = [p for p in policies if p['source'] == 'policy_db' and p['valid_from'] <= day
                  and (p.get('valid_to') is None or day <= p['valid_to'])]
    if applicable:
        return {**max(applicable, key=lambda p: (p['valid_from'], p['policy_id'])), 'abstain': False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
