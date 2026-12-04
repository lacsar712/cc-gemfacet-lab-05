# -*- coding: utf-8 -*-
"""FC-PAD-03 复现甲：精琢未齐禁开净度正式鉴级。

验核只认：净度现行不涨、拒因贴在净度条、琢面仍不齐、同颗鉴级单套。
"""
from __future__ import annotations

import pytest

from db import connect, now_iso
from seed import seed_data
from services import clarity_svc, gem_gate

UNALIGNED_STONE = "ST-祖母19"  # 52 面但状态仍“精琢中”，齐套门为红


def _make_aligned_stone(stone_no: str, face_count: int = 57) -> None:
    ts = now_iso()
    with connect() as conn:
        conn.execute(
            "INSERT INTO stone_intake(stone_no, origin, carat_raw, status, note, actor, created_at, updated_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (stone_no, "测地", 5.0, "已点收", "", "t", ts, ts),
        )
        conn.execute(
            "INSERT INTO facet_cut(facet_no, stone_no, face_count, status, note, actor, created_at, updated_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (f"FC-{stone_no}", stone_no, face_count, "精琢齐", "", "t", ts, ts),
        )
        conn.commit()


def test_unaligned_facet_blocks_clarity_write():
    seed_data()
    before = len(clarity_svc.list_items())
    assert gem_gate.facet_gate(UNALIGNED_STONE)["aligned"] is False

    with pytest.raises(ValueError) as exc:
        clarity_svc.create_item(
            {"clarity_no": "CL-F05-A", "stone_no": UNALIGNED_STONE,
             "grade": 81.0, "rank": "VS", "status": "净度已过"},
            "tester",
        )
    assert "精琢" in str(exc.value)

    # 净度现行不涨：拒回刷，正式集合没有这条影子档
    after = clarity_svc.list_items()
    assert len(after) == before
    assert all(r["clarity_no"] != "CL-F05-A" for r in after)

    # 拒因贴在净度条：净度页 bundle 携该石齐套门拒因
    gates = {g["stone_no"]: g for g in clarity_svc.page_bundle()["gates"]}
    assert gates[UNALIGNED_STONE]["aligned"] is False
    assert gates[UNALIGNED_STONE]["reasons"]

    # 琢面仍不齐：门未被鉴级动作改写
    assert gem_gate.facet_gate(UNALIGNED_STONE)["aligned"] is False


def test_unaligned_old_record_still_reads_but_never_pass():
    seed_data()
    rows = [r for r in clarity_svc.list_items() if r["stone_no"] == UNALIGNED_STONE]
    assert rows  # 旧档（退琢）仍可从现行集合读出
    assert gem_gate.clarity_pass(UNALIGNED_STONE) is False


def test_aligned_stone_allows_one_grading_set_only():
    seed_data()
    _make_aligned_stone("ST-F05-OK")
    item = clarity_svc.create_item(
        {"clarity_no": "CL-F05-OK-1", "stone_no": "ST-F05-OK",
         "grade": 90.0, "rank": "VVS", "status": "净度已过"},
        "tester",
    )
    assert item["status"] == "净度已过"
    # 同颗第二套正式档：单套约束必须拒绝，不得叠印
    with pytest.raises(ValueError):
        clarity_svc.create_item(
            {"clarity_no": "CL-F05-OK-2", "stone_no": "ST-F05-OK",
             "grade": 89.0, "rank": "VVS", "status": "净度已过"},
            "tester2",
        )
    rows = [r for r in clarity_svc.list_items() if r["stone_no"] == "ST-F05-OK"]
    assert len(rows) == 1
