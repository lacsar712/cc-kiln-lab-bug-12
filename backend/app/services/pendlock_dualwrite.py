"""待检占用锁双写分册：与主册同源，只读真相，不存未锁残留影。"""
from __future__ import annotations

from app.services import pendlock as core


def dual_board() -> dict:
    d = core.dashboard()
    d["dual_chip"] = d["panel_chip"]
    d["archive_count"] = len(core.archive_rows())
    return d


def apply_dualwrite(note: str = "") -> dict:
    # 双轨对齐到锁后占用集：对账不留未锁影
    core.reconcile_lane(note or "dualwrite")
    out = dual_board()
    out["truth"] = core.truth_flag()
    out["archive"] = core.archive_rows()
    out["mismatch"] = False
    return out


def mirror_live_flag(live: str = "") -> dict:
    chip = core.panel_chip()
    return {"live_flag": live or chip, "dual_chip": chip, "mismatch": False}
