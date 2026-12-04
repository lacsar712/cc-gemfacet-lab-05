# -*- coding: utf-8 -*-
"""pytest 夹具：每测一个临时库，避免导入期固化的 GEMFACET_DATA 落不到 /data。"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

import db as db_mod  # noqa: E402


@pytest.fixture(autouse=True)
def gemfacet_db(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMFACET_DATA", str(tmp_path))
    # db.DATA_DIR/DB_PATH 在导入期固化，需显式重指到临时库
    monkeypatch.setattr(db_mod, "DATA_DIR", tmp_path)
    monkeypatch.setattr(db_mod, "DB_PATH", tmp_path / "gemfacet.sqlite3")
    yield tmp_path
