"""标待检后窑位未锁审计汇总。"""
from __future__ import annotations

from app.services import pendlock as core
from app.services import pendlock_cutover as cut
from app.services import pendlock_dualwrite as dual


def audit_summary():
    return {
        "core": core.dashboard(),
        "cutover": cut.board(),
        "dual": dual.dual_board(),
        "half": core.half_fix_display(),
    }
