# -*- coding: utf-8 -*-
"""FC-PAD-03 复现丙（race_gf_clarity_05）：两名鉴级员并发落净度，禁止双成。"""
from __future__ import annotations

import threading

from db import connect, now_iso
from seed import seed_data
from services import clarity_svc


def _make_aligned_stone(stone_no: str = "ST-F05-RACE") -> None:
    seed_data()
    ts = now_iso()
    with connect() as conn:
        conn.execute(
            "INSERT INTO stone_intake(stone_no, origin, carat_raw, status, note, actor, created_at, updated_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (stone_no, "测地", 7.0, "已点收", "", "t", ts, ts),
        )
        conn.execute(
            "INSERT INTO facet_cut(facet_no, stone_no, face_count, status, note, actor, created_at, updated_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            ("FC-RACE", stone_no, 57, "精琢齐", "", "t", ts, ts),
        )
        conn.commit()


def test_race_gf_clarity_05():
    stone_no = "ST-F05-RACE"
    _make_aligned_stone(stone_no)
    barrier = threading.Barrier(2)
    results: list[dict] = []
    errors: list[Exception] = []

    def grade(clarity_no: str, actor: str) -> None:
        barrier.wait(timeout=10)
        try:
            item = clarity_svc.create_item(
                {"clarity_no": clarity_no, "stone_no": stone_no,
                 "grade": 88.0, "rank": "VS", "status": "净度已过"},
                actor,
            )
            results.append(item)
        except Exception as exc:  # noqa: BLE001 - 并发线程须回收异常
            errors.append(exc)

    t1 = threading.Thread(target=grade, args=("CL-RACE-1", "鉴级员甲"))
    t2 = threading.Thread(target=grade, args=("CL-RACE-2", "鉴级员乙"))
    t1.start()
    t2.start()
    t1.join(15)
    t2.join(15)

    rows = [r for r in clarity_svc.list_items() if r["stone_no"] == stone_no]
    assert len(results) == 1, f"两名鉴级员双成：{results}"
    assert len(errors) == 1
    assert isinstance(errors[0], ValueError)
    assert len(rows) == 1  # 同颗鉴级单套，不得叠两份鉴级档
