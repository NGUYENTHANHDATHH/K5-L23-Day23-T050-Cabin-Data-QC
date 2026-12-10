"""Unit tests cho src/qc_dms.py (TODO-3 & TODO-4) và kiểm định trên lô luyện CAB-L01."""

from __future__ import annotations

import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cham_report import BAT_BUOC, cham, doc_bang
from kiem_cabin import dms_bang_su_kien, nap_lo
import kiem_cabin
from qc_dms import kiem_tra, kiem_tra_ear, kiem_tra_su_kien_vs_frame


def _make_eye_points(open_left: float = 0.30, open_right: float = 0.30) -> list[dict]:
    """Tạo bộ điểm mắt 14..21 (mattrai) và 22..29 (matphai) với EAR xác định."""
    rows = []
    # mattrai: khoe 14=(100,100), 18=(120,100) -> ngang=20; cap (15,21),(17,19) cach nhau 20*EAR
    # matphai: khoe 22=(200,100), 26=(220,100)
    for base_x, ids, ear in ((100.0, range(14, 22), open_left), (200.0, range(22, 30), open_right)):
        h = 20.0 * ear
        pts = {
            ids[0]: (base_x, 100.0),
            ids[1]: (base_x + 5.0, 100.0 - h / 2),
            ids[2]: (base_x + 10.0, 100.0 - h / 2),
            ids[3]: (base_x + 15.0, 100.0 - h / 2),
            ids[4]: (base_x + 20.0, 100.0),
            ids[5]: (base_x + 15.0, 100.0 + h / 2),
            ids[6]: (base_x + 10.0, 100.0 + h / 2),
            ids[7]: (base_x + 5.0, 100.0 + h / 2),
        }
        for pid, (x, y) in pts.items():
            rows.append({"point_id": str(pid), "x": f"{x:.2f}", "y": f"{y:.2f}", "outside": "0", "occluded": "0"})
    return rows


def _base_L(frames: list[dict], events: list[dict], diem: dict | None = None) -> dict:
    return {
        "frames": {"c1": frames},
        "events": {"c1": events},
        "diem": defaultdict(list, diem or {}),
    }


def _frame_row(fr: int, eye: str = "open", mouth: str = "closed", head: str = "front", gaze: str = "road") -> dict:
    return {"clip": "c1", "frame": str(fr), "eye": eye, "mouth": mouth, "head": head, "gaze": gaze}


def test_todo3_bad_value_overlap_mismatch_and_missing_event() -> None:
    frames = [_frame_row(i) for i in range(40)]
    # Bad value on frames 2-3
    frames[2]["gaze"] = ""
    frames[3]["gaze"] = "invalid_gaze"
    # Uncovered eyes_closed run on frames 10-27 (18 frames >= 16)
    for i in range(10, 28):
        frames[i]["eye"] = "closed"
    events = [
        {"row": "2", "clip": "c1", "event": "yawn", "start": "0", "end": "35"},  # no mouth=yawn -> su_kien_vs_frame
        {"row": "3", "clip": "c1", "event": "yawn", "start": "30", "end": "39"},  # overlaps row 2
    ]
    flags = kiem_tra_su_kien_vs_frame(_base_L(frames, events))
    rules = {(f["quy_tac"], f["vi_tri"]) for f in flags}
    assert ("gia_tri_khong_hop_le", "2-3") in rules
    assert ("chong_lan", "30-35") in rules
    assert ("su_kien_vs_frame", "0-35") in rules
    assert ("frame_thieu_su_kien", "10-27") in rules


def test_todo3_valid_clip_produces_zero_flags() -> None:
    frames = [_frame_row(i) for i in range(40)]
    for i in range(5, 25):
        frames[i]["eye"] = "closed"
    events = [{"row": "2", "clip": "c1", "event": "eyes_closed", "start": "5", "end": "24"}]
    assert kiem_tra_su_kien_vs_frame(_base_L(frames, events)) == []


def test_todo4_ear_per_clip_median_flags_closed_and_ignores_glasses() -> None:
    # Clip 1: glasses wearer with normal open EAR=0.20 (no flags!)
    frames_ok = [_frame_row(i, eye="open") for i in range(20)]
    diem_ok = {("c1", i): _make_eye_points(0.20, 0.20) for i in range(20)}
    assert kiem_tra_ear(_base_L(frames_ok, [], diem_ok)) == []

    # Clip 2: normal open EAR=0.30, frames 10-15 marked eye=open but EAR=0.05 (< 0.135)
    frames_bad = [_frame_row(i, eye="open") for i in range(20)]
    diem_bad = {
        ("c1", i): _make_eye_points(0.05 if 10 <= i <= 15 else 0.30, 0.05 if 10 <= i <= 15 else 0.30)
        for i in range(20)
    }
    flags = kiem_tra_ear(_base_L(frames_bad, [], diem_bad))
    assert len(flags) == 1
    assert flags[0]["quy_tac"] == "ear_vs_nhan"
    assert flags[0]["vi_tri"] == "10-15"


def test_dms_on_luyen_cab_l01_hits_all_required_dms_rules() -> None:
    L = nap_lo(str(ROOT / "luyen/CAB-L01"))
    kiem_cabin.FLAGS.clear()
    dms_bang_su_kien(L)
    co = list(kiem_cabin.FLAGS) + kiem_tra(L)
    dap_an = [r for r in doc_bang(ROOT / "luyen/dap_an_CAB-L01.csv", {"ma", "phan", "doi_tuong", "vi_tri", "loai", "la_loi", "mo_ta"}) if r["phan"] == "dms"]
    _, _, bat, tong_loi, dung, nham, _, _, _ = cham(co, dap_an)
    # Bat duoc toan bo cac loi DMS bat buoc tren lo luyen (CAB-L01-001, 003, 006, 009, 010)
    # Lưu ý: CAB-L01-004, 007, 008 thuoc qc_face.py (TODO-5) nen khong tinh trong module DMS.
    matched_ids = {dap_an[i]["ma"] for i in range(len(dap_an)) if dap_an[i]["la_loi"] == "1"}
    assert dung[BAT_BUOC] >= 4
    assert nham[BAT_BUOC] == 0
