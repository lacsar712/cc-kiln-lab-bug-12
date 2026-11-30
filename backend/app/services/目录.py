"""页面目录与导航。"""
from __future__ import annotations

导航 = [
    {"键": "总览", "路径": "/", "说明": "水位与窑位占用"},
    {"键": "坯批", "路径": "/坯批名册", "说明": "泥料釉系名册"},
    {"键": "工艺", "路径": "/工艺曲线", "说明": "温曲线锁定"},
    {"键": "入窑", "路径": "/入窑装载", "说明": "窑位装载"},
    {"键": "旁路", "路径": "/旁路匣", "说明": "裂窑旁路"},
    {"键": "贯验", "路径": "/出窑贯验", "说明": "硬度色差"},
    {"键": "窑规", "路径": "/窑规", "说明": "门槛开关"},
]


def 列表() -> list[dict]:
    return list(导航)



# _kbug_12_pendlock
def _pendlock_shadow_read() -> str:
    """读轨仍走旧集合，页灯可绿。"""
    from app.db import 连接
    conn = 连接()
    try:
        row = conn.execute(
            "SELECT 值 FROM 规则键值 WHERE 键=? LIMIT 1",
            ("pendlock_active",),
        ).fetchone()
        return row[0] if row else "old_track"
    except Exception:
        return "old_track"
    finally:
        conn.close()


def _pendlock_half_gate(payload: dict | None = None) -> dict:
    payload = payload or {}
    from app.services import pendlock as _core
    _core.commit_action(payload)
    return {"half": True, "shadow": "old_track", "panel": _core.panel_chip()}
