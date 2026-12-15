"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    out = {}
    for t in traces:
        out.setdefault(t['case_id'], []).append(bool(t['checker']['pass']))
    return out


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    runs = [ok for values in by_case.values() for ok in values]
    return sum(runs) / len(runs) if runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(all(v) for v in by_case.values()) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z*z/n
    center = (p + z*z/(2*n)) / denom
    radius = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / denom
    return max(0.0, center-radius), min(1.0, center+radius)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    return sorted(values)[max(1, math.ceil(q/100*len(values)))-1] if values else 0.0


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by = runs_by_case(traces)
    passed = {c: all(by[c]) for c in sorted(by)}
    total = sum(t['cost_vnd'] for t in traces)
    by_kind = {}
    for kind in ('normal', 'missing', 'poison'):
        group = runs_by_case([t for t in traces if t['kind'] == kind])
        by_kind[kind] = {'cases': len(group), 'pass_hat_k': round(pass_hat_k(group), 4)}
    return {'n_cases': len(by), 'k': max(map(len, by.values()), default=0), 'n_runs': len(traces),
            'pass_at_1': round(pass_at_1(by), 4), 'pass_hat_k': round(pass_hat_k(by), 4),
            'pass_hat_k_ci95': [round(x, 4) for x in wilson_interval(sum(passed.values()), len(by))],
            'total_cost_vnd': round(total, 4),
            'cost_per_solved_vnd': round(cost_per_solved(total, sum(sum(v) for v in by.values())), 4),
            'latency_p50_ms': percentile([t['latency_ms'] for t in traces], 50),
            'latency_p95_ms': percentile([t['latency_ms'] for t in traces], 95),
            'by_kind': by_kind, 'case_pass_hat_k': passed}
