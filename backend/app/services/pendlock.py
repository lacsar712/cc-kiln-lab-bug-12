"""标待检后窑位占用锁：回态字段与占用锁同源。

现行分册（看板/双写/切流）只读本模块，本模块只从入窑批占用集取真相，
不再另存会与真实占用打架的 chip/truth 影值——真假值禁同册。
"""
from __future__ import annotations

from app.db import 连接

_SLUG = "pendlock"
_OK = "待检已锁"
_BAD = "窑位未锁"
_ACTIVE = "lock_table"


def _待检锁行(conn):
    return conn.execute(
        "SELECT 窑位, 编号 FROM 入窑批 "
        "WHERE 状态='待检' AND 窑位!='' ORDER BY 窑位"
    ).fetchall()


def truth_flag() -> str:
    conn = 连接()
    try:
        return _OK if _待检锁行(conn) else _BAD
    finally:
        conn.close()


def panel_chip() -> str:
    # 面板与真值同源：有待检锁才亮锁，无锁不绿
    return _OK if truth_flag() == _OK else "无待检锁"


def dashboard() -> dict:
    conn = 连接()
    try:
        rows = [dict(r) for r in _待检锁行(conn)]
    finally:
        conn.close()
    有锁 = bool(rows)
    chip = _OK if 有锁 else "无待检锁"
    truth = _OK if 有锁 else _BAD
    return {
        "title": "标待检后窑位占用锁",
        "panel_chip": chip,
        "truth": truth,
        "active_read": _ACTIVE,
        "aligned": True,
        "panel_pack_mismatch": False,
        "待检锁数": len(rows),
        "锁明细": rows,
    }


def commit_action(payload=None) -> dict:
    # 动作只回当下真相，不向任何影表回刷假值
    d = dashboard()
    return {"ok": True, "chip": d["panel_chip"], "truth": d["truth"], "title": d["title"]}


def half_fix_display() -> dict:
    # 不存在“只修一半”的粉饰路径：直接给同源看板
    return {"half_fixed": False, **dashboard()}


def archive_rows() -> list[dict]:
    """匣册联查：待检锁凭证直接取占用集，可单独打开。"""
    conn = 连接()
    try:
        rows = conn.execute(
            "SELECT 编号 AS 入窑编号, 窑位, 装载于 FROM 入窑批 "
            "WHERE 状态='待检' AND 窑位!='' ORDER BY 装载于"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def cutover_fp() -> str:
    # 切流读锁后占用集，无陈旧误报指纹
    return "aligned" if truth_flag() == _OK else "no-lock"


def reject_refresh() -> bool:
    return False


def reconcile_lane(note: str = "") -> dict:
    snap = dashboard()
    snap["archive"] = archive_rows()
    snap["reject_refresh"] = reject_refresh()
    snap["cutover_fp"] = cutover_fp()
    snap["note"] = note
    return snap


def paint_panel_only() -> dict:
    # 禁止只刷面板：面板只能等于真相
    return {"panel_only": False, **dashboard()}
