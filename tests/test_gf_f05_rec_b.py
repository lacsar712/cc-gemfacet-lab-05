# -*- coding: utf-8 -*-
"""FC-PAD-03 复现乙：鉴级齐套灯不得把未齐涂成可鉴绿。

灯只认权威齐套门：状态=精琢齐 且 面数>=52，缺一即红。
"""
from __future__ import annotations

from db import connect, now_iso
from seed import seed_data
from services import clarity_svc, gem_gate


def test_lamp_red_when_status_even_if_count_looks_full():
    seed_data()
    gate = gem_gate.facet_gate("ST-祖母19")  # 52 面够数，但仍是“精琢中”
    assert gate["face_count"] == 52
    assert gate["facet_status"] == "精琢中"
    assert gate["aligned"] is False
    assert gate["lamp"] == "red"
    assert any("精琢" in r for r in gate["reasons"])


def test_lamp_green_only_when_status_and_count_both_pass():
    seed_data()
    gate = gem_gate.facet_gate("ST-紫晶07")
    assert gate["face_count"] >= 52
    assert gate["facet_status"] == "精琢齐"
    assert gate["aligned"] is True
    assert gate["lamp"] == "green"
    assert gate["reasons"] == []


def test_count_trap_under_52_stays_red():
    seed_data()
    ts = now_iso()
    with connect() as conn:
        conn.execute(
            "INSERT INTO stone_intake(stone_no, origin, carat_raw, status, note, actor, created_at, updated_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            ("ST-F05-TRAP", "测地", 5.0, "已点收", "", "t", ts, ts),
        )
        conn.execute(
            "INSERT INTO facet_cut(facet_no, stone_no, face_count, status, note, actor, created_at, updated_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            ("FC-TRAP", "ST-F05-TRAP", 51, "精琢齐", "", "t", ts, ts),
        )
        conn.commit()
    gate = gem_gate.facet_gate("ST-F05-TRAP")
    assert gate["facet_status"] == "精琢齐"  # 状态齐也不行
    assert gate["face_count"] == 51
    assert gate["aligned"] is False
    assert gate["lamp"] == "red"


def test_clarity_page_lamps_split_unaligned_from_graded():
    seed_data()
    lamps = {g["stone_no"]: g for g in gem_gate.grading_lamps()}
    bad = lamps["ST-祖母19"]
    assert bad["lamp"] == "red"
    assert bad["bucket"] == "unaligned"  # 未齐桶，不得混进可鉴绿
    ok = lamps["ST-紫晶07"]
    assert ok["lamp"] == "green"
    assert ok["bucket"] == "graded"  # 已鉴正式集合
    # 净度条同样挂着这套灯与拒因
    page_gates = {g["stone_no"]: g for g in clarity_svc.page_bundle()["gates"]}
    assert page_gates["ST-祖母19"]["lamp"] == "red"
    assert page_gates["ST-祖母19"]["reasons"]
