"""争用失败测（kiln-bug-12 丙红）。

双标待检互盖、未锁占用 → 本支应亮红，修复后转绿。
含两路争窑并发脚本：数据库层唯一约束兜底，检查-再写竞态也不许双装。
"""
from __future__ import annotations

import sqlite3
import threading

import pytest

from app import db
from app.seed import 确保种子
from app.services import 入窑 as 入窑服
from app.services import 坯批 as 坯批服
from app.services import 工艺 as 工艺服


def _备料(序号: str):
    坯批服.新建({"编号": f"BP-C-{序号}", "釉系": "青瓷", "泥料": "高岭泥", "件数": 4})
    工艺服.新建(
        {
            "编号": f"CRV-C-{序号}",
            "名称": f"丙峰{序号}",
            "峰值温度": 1240,
            "保温分钟": 40,
            "升温斜率": 2.0,
            "最低硬度": 7.0,
        }
    )


def test_双标待检不得互盖占用():
    确保种子()
    _备料("1")
    _备料("2")
    入窑服.装载(
        {"编号": "IN-C1", "坯批编号": "BP-C-1", "工艺编号": "CRV-C-1",
         "窑位": "窑位-丙一", "实测峰值": 1242}
    )
    入窑服.装载(
        {"编号": "IN-C2", "坯批编号": "BP-C-2", "工艺编号": "CRV-C-2",
         "窑位": "窑位-丙二", "实测峰值": 1242}
    )
    入窑服.标待检("IN-C1")
    入窑服.标待检("IN-C2")
    # 两条待检的窑位都必须留得住，互不相盖
    assert 入窑服.详情("IN-C1")["窑位"] == "窑位-丙一"
    assert 入窑服.详情("IN-C2")["窑位"] == "窑位-丙二"

    _备料("3")
    with pytest.raises(ValueError, match="占用"):
        入窑服.装载(
            {"编号": "IN-C3", "坯批编号": "BP-C-3", "工艺编号": "CRV-C-3",
             "窑位": "窑位-丙一", "实测峰值": 1243}
        )


def test_两路争窑并发只许一成():
    确保种子()
    def _装(序号: str):
        _备料(序号)

    t1 = threading.Thread(target=_装, args=("T1",))
    t2 = threading.Thread(target=_装, args=("T2",))
    t1.start(); t2.start(); t1.join(); t2.join()

    目标窑位 = "窑位-并发"
    结果: list[str] = []
    锁 = threading.Lock()
    齐 = threading.Barrier(2)

    def 争(入号: str, 坯号: str):
        齐.wait()
        try:
            入窑服.装载(
                {"编号": 入号, "坯批编号": 坯号, "工艺编号": "CRV-C-T1",
                 "窑位": 目标窑位, "实测峰值": 1242}
            )
            with 锁:
                结果.append("成")
        except ValueError:
            with 锁:
                结果.append("败")
        except sqlite3.OperationalError:
            with 锁:
                结果.append("败")

    w1 = threading.Thread(target=争, args=("IN-CT1", "BP-C-T1"))
    w2 = threading.Thread(target=争, args=("IN-CT2", "BP-C-T2"))
    w1.start(); w2.start(); w1.join(); w2.join()

    assert sorted(结果) == ["成", "败"]
    # 库里同窑位在窑/待检只许一条
    conn = db.连接()
    try:
        n = conn.execute(
            "SELECT COUNT(*) FROM 入窑批 WHERE 窑位=? AND 状态 IN ('在窑','待检')",
            (目标窑位,),
        ).fetchone()[0]
    finally:
        conn.close()
    assert n == 1
