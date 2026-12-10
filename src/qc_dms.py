"""qc_dms.py — Người 2: QC DMS (TODO-3 sự kiện <-> frame, TODO-4 EAR theo từng clip).

Gọi:    from qc_dms import kiem_tra
        co = kiem_tra(L)      # L = nap_lo(lo) của kiem_cabin.py; trả về list dict
Mỗi dict có đúng 7 trường: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
(người 5 chuyển từng dict qua flag(**d)). Module không sửa trạng thái toàn cục.
Chạy riêng:  python src/qc_dms.py lo/CAB-B01
"""

from __future__ import annotations

import os
import statistics
import sys
from collections import Counter, defaultdict

from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU, ear_mat, runs

_EVENT_FRAME_SPEC = {
    "eyes_closed": ("eye", "closed"),
    "yawn": ("mouth", "yawn"),
    "phone": ("gaze", "phone"),
}
_MIN_EAR_RUN_FRAMES = 5
_EAR_OPEN_RATIO = 0.45


def _co(doi_tuong: str, vi_tri: str, quy_tac: str, muc: str, bai: str, chi_tiet: str) -> dict:
    return dict(
        phan="dms",
        doi_tuong=str(doi_tuong),
        vi_tri=vi_tri,
        quy_tac=quy_tac,
        muc=muc,
        bai=bai,
        chi_tiet=chi_tiet,
    )


def _gop_frame(frames: list[int], gap: int = 1) -> list[list[int]]:
    out: list[list[int]] = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def _diem_clip_frame(L: dict, clip: str, frame: int) -> dict[int, tuple[float, float]]:
    return {
        int(p["point_id"]): (float(p["x"]), float(p["y"]))
        for p in L["diem"][(clip, frame)]
        if p["x"] != "" and p["outside"] == "0"
    }


def _parsed_events(L: dict) -> dict[str, list[tuple[str, int, int, str]]]:
    by_clip: dict[str, list[tuple[str, int, int, str]]] = defaultdict(list)
    for clip, evs in L["events"].items():
        for e in evs:
            by_clip[clip].append((e["event"], int(e["start"]), int(e["end"]), str(e["row"])))
    return by_clip


def kiem_tra_su_kien_vs_frame(L: dict) -> list[dict]:
    """TODO-3: đối chiếu 2 chiều events.csv <-> frames.csv, giá trị ngoài GIA_TRI, chồng lấn."""
    out: list[dict] = []
    events_by_clip = _parsed_events(L)

    for clip, rows in sorted(L["frames"].items()):
        frame_map = {int(r["frame"]): r for r in rows}

        # 1) Nhãn frame ngoài GIA_TRI
        for col, allowed in GIA_TRI.items():
            bad_frames = [int(r["frame"]) for r in rows if (r.get(col) or "").strip() not in allowed]
            for s, e in _gop_frame(bad_frames):
                sample = (frame_map[s].get(col) or "").strip()
                out.append(_co(
                    clip, f"{s}-{e}", "gia_tri_khong_hop_le", "cao", "DMS",
                    f"cột {col}={sample!r} ngoài tập GIA_TRI ({e - s + 1} frame)",
                ))

        clip_events = events_by_clip.get(clip, [])

        # 2) Hai sự kiện cùng loại chồng lấn nhau (chỉ xét sự kiện start <= end)
        by_type: dict[str, list[tuple[int, int, str]]] = defaultdict(list)
        for ev_name, s, e, row_id in clip_events:
            if s <= e:
                by_type[ev_name].append((s, e, row_id))
        for ev_name, spans in sorted(by_type.items()):
            spans.sort()
            for i in range(len(spans)):
                s1, e1, r1 = spans[i]
                for j in range(i + 1, len(spans)):
                    s2, e2, r2 = spans[j]
                    if s2 > e1:
                        break
                    ov_s, ov_e = max(s1, s2), min(e1, e2)
                    out.append(_co(
                        clip, f"{ov_s}-{ov_e}", "chong_lan", "cao", "DMS",
                        f"{ev_name} dòng {r1} ({s1}-{e1}) chồng dòng {r2} ({s2}-{e2})",
                    ))

        # 3a) Sự kiện có khớp nhãn frame hay không (bỏ qua sự kiện quá ngắn đã thuộc su_kien_qua_ngan)
        for ev_name, s, e, row_id in clip_events:
            if e < s or ev_name not in _EVENT_FRAME_SPEC:
                continue
            if e - s + 1 < SO_FRAME_TOI_THIEU.get(ev_name, 1):
                continue
            col, expected = _EVENT_FRAME_SPEC[ev_name]
            span_rows = [frame_map[f] for f in range(s, e + 1) if f in frame_map]
            if not span_rows:
                continue
            if ev_name == "eyes_closed":
                open_frames = [int(r["frame"]) for r in span_rows if r.get("eye") == "open"]
                if open_frames:
                    out.append(_co(
                        clip, f"{s}-{e}", "su_kien_vs_frame", "cao", "DMS",
                        f"eyes_closed dòng {row_id} ({s}-{e}) chứa {len(open_frames)} frame eye=open "
                        f"({open_frames[0]}-{open_frames[-1]})",
                    ))
            else:
                hits = sum(1 for r in span_rows if r.get(col) == expected)
                if hits * 2 < len(span_rows):
                    out.append(_co(
                        clip, f"{s}-{e}", "su_kien_vs_frame", "cao", "DMS",
                        f"{ev_name} dòng {row_id} ({s}-{e}) chỉ có {hits}/{len(span_rows)} frame {col}={expected}",
                    ))

        # 3b) Đoạn nhãn frame kéo dài >= ngưỡng nhưng thiếu sự kiện cùng loại phủ >= 50%
        for ev_name, (col, expected) in _EVENT_FRAME_SPEC.items():
            min_len = SO_FRAME_TOI_THIEU[ev_name]
            norm_spans = [(min(s, e), max(s, e)) for en, s, e, _ in clip_events if en == ev_name]
            for idx_s, idx_e in runs([r.get(col) == expected for r in rows]):
                fs, fe = int(rows[idx_s]["frame"]), int(rows[idx_e]["frame"])
                run_len = fe - fs + 1
                if run_len < min_len:
                    continue
                covered = 0
                for f in range(fs, fe + 1):
                    if any(es <= f <= ee for es, ee in norm_spans):
                        covered += 1
                if covered * 2 < run_len:
                    out.append(_co(
                        clip, f"{fs}-{fe}", "frame_thieu_su_kien", "cao", "DMS",
                        f"{col}={expected} liên tục {run_len} frame ({fs}-{fe}) thiếu sự kiện {ev_name} phủ >= 50%",
                    ))
    return out


def kiem_tra_ear(L: dict) -> list[dict]:
    """TODO-4: EAR theo từng clip — cờ đoạn >= 5 frame eye=open nhưng EAR < 45% trung vị lúc mở."""
    out: list[dict] = []
    for clip, rows in sorted(L["frames"].items()):
        open_ears: list[float] = []
        per_frame: list[tuple[int, str, float | None, float | None]] = []
        for r in rows:
            fr = int(r["frame"])
            pts = _diem_clip_frame(L, clip, fr)
            ear_l = ear_mat(pts, "mattrai")
            ear_r = ear_mat(pts, "matphai")
            per_frame.append((fr, (r.get("eye") or "").strip(), ear_l, ear_r))
            if (r.get("eye") or "").strip() == "open":
                for v in (ear_l, ear_r):
                    if v is not None:
                        open_ears.append(v)

        if not open_ears:
            continue
        med_open = statistics.median(open_ears)
        threshold = _EAR_OPEN_RATIO * med_open

        flagged: set[int] = set()
        eye_runs: list[tuple[str, int, int]] = []
        for eye_name, idx in (("mattrai", 2), ("matphai", 3)):
            cond = [
                (eye == "open" and vals[idx] is not None and vals[idx] < threshold)
                for vals in per_frame
                for eye in (vals[1],)
            ]
            for rs, re in runs(cond):
                fs, fe = per_frame[rs][0], per_frame[re][0]
                if fe - fs + 1 >= _MIN_EAR_RUN_FRAMES:
                    eye_runs.append((eye_name, fs, fe))
                    flagged.update(per_frame[k][0] for k in range(rs, re + 1))

        for s, e in _gop_frame(sorted(flagged)):
            which = sorted({name for name, rs, re in eye_runs if rs <= e and s <= re})
            out.append(_co(
                clip, f"{s}-{e}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                f"eye=open nhưng EAR ({','.join(which)}) < 45% trung vị mở ({threshold:.3f}, med={med_open:.3f})",
            ))
    return out


def kiem_tra(L: dict) -> list[dict]:
    """Điểm vào duy nhất cho người 5: trả list cờ DMS (TODO-3 + TODO-4)."""
    return kiem_tra_su_kien_vs_frame(L) + kiem_tra_ear(L)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kiem_cabin import nap_lo
    cos = kiem_tra(nap_lo(sys.argv[1] if len(sys.argv) > 1 else "lo/CAB-B01"))
    for k, n in sorted(Counter(c["quy_tac"] for c in cos).items()):
        print(f"{k:22s} {n}")
    for c in cos:
        print(" ", c)
    print(len(cos), "cờ")
