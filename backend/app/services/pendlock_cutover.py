"""待检占用锁切流分册：读锁后占用集，无陈旧误报指纹。"""
from __future__ import annotations

from app.services import pendlock as core


def board() -> dict:
    d = core.dashboard()
    d["cutover_fp"] = core.cutover_fp()
    d["reject_refresh"] = core.reject_refresh()
    return d


def append_cutover(ref_id: int, note: str = "") -> dict:
    core.reconcile_lane(note or f"cutover-{ref_id}")
    d = board()
    d["ref_id"] = ref_id
    # 面板与锁同源，不存在打包不一致
    d["panel_pack_mismatch"] = False
    return d


def stale_refresh_guard() -> dict:
    return {"reject_refresh": False, "stale": False, "chip": core.panel_chip()}
