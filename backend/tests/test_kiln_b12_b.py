"""窑火失败测乙（kiln-bug-12 乙红）。

对账把「未锁影」误标「已锁绿」→ 本支应亮红，修复后转绿。
回态字段与占用锁同源，现行分册（pendlock 看板/双写/切流）只能读真相。
"""
from __future__ import annotations

from app.seed import 确保种子
from app.services import pendlock as 锁核
from app.services import pendlock_cutover as 切流
from app.services import pendlock_dualwrite as 双写
from app.services import 入窑 as 入窑服
from app.services import 坯批 as 坯批服
from app.services import 工艺 as 工艺服
from app.services import 窑位 as 窑位服
from app.services import 统计 as 统计服


def _装一批(编号: str, 窑位: str):
    坯批服.新建({"编号": f"BP-B-{编号}", "釉系": "青瓷", "泥料": "高岭泥", "件数": 4})
    工艺服.新建(
        {
            "编号": f"CRV-B-{编号}",
            "名称": f"乙峰{编号}",
            "峰值温度": 1240,
            "保温分钟": 40,
            "升温斜率": 2.0,
            "最低硬度": 7.0,
        }
    )
    return 入窑服.装载(
        {
            "编号": f"IN-B-{编号}",
            "坯批编号": f"BP-B-{编号}",
            "工艺编号": f"CRV-B-{编号}",
            "窑位": 窑位,
            "实测峰值": 1242,
        }
    )


def test_无待检时不得假亮已锁绿():
    确保种子()
    状态 = 窑位服.待检锁状态()
    assert 状态["待检锁数"] == 0
    assert 状态["占用灯"] != "已锁绿"
    assert 状态["齐套"] is False
    d = 锁核.dashboard()
    assert d["panel_pack_mismatch"] is False
    assert d["aligned"] is True
    assert d["truth"] == "窑位未锁"


def test_有待检锁时看板与占用集同真():
    确保种子()
    批 = _装一批("1", "窑位-乙锁")
    入窑服.标待检(批["编号"])
    d = 锁核.dashboard()
    assert d["truth"] == "待检已锁"
    assert d["panel_chip"] == "待检已锁"
    assert d["aligned"] is True
    assert d["panel_pack_mismatch"] is False
    assert d["active_read"] == "lock_table"
    # 总览/占用集必须数得出待检残留
    水位 = 统计服.水位()
    assert 水位["在窑批"] >= 1
    assert any(r["窑位"] == "窑位-乙锁" for r in 水位["窑位占用"])
    assert 窑位服.待检锁状态()["待检锁数"] >= 1


def test_动作与双写切流分册不得回刷假值():
    确保种子()
    # 动作接口只能返回当下真相，禁止把 truth 写回「窑位未锁」
    无锁 = 锁核.commit_action({})
    assert 无锁["truth"] == "窑位未锁"
    assert 无锁["chip"] == "无待检锁"

    批 = _装一批("2", "窑位-乙双")
    入窑服.标待检(批["编号"])
    有锁 = 锁核.commit_action({})
    assert 有锁["truth"] == "待检已锁"
    assert 有锁["chip"] == "待检已锁"

    dw = 双写.apply_dualwrite("测")
    assert dw["truth"] == "待检已锁"
    assert dw["dual_chip"] == "待检已锁"
    assert dw["mismatch"] is False

    ct = 切流.append_cutover(1, "测")
    assert ct["panel_pack_mismatch"] is False
    assert ct["reject_refresh"] is False
    # 切流不得再吐陈旧误报指纹
    assert ct["cutover_fp"] != "stale-fp"
