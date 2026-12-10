"""qc_hoso.py — Người 1: QC hồ sơ (TODO-1 kiểm phiếu đồng ý, TODO-2 chia tập + ma trận phủ).

Gọi:    from qc_hoso import kiem_tra
        co = kiem_tra(L)      # L = nap_lo(lo) của kiem_cabin.py; trả về list dict
Mỗi dict có đúng 7 trường: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
(người 5 chuyển từng dict qua flag(**d)). Module không sửa trạng thái toàn cục.
Chạy riêng:  python src/qc_hoso.py lo/CAB-B01
"""
import os
import re
import sys
from collections import Counter, defaultdict

CAC_O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
NGUONG_MAC_DINH = 10


def _co(doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    return dict(phan="hoso", doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                muc=muc, bai=bai, chi_tiet=chi_tiet)


def _la_that(r):
    """Clip thật = source 'real'. Mọi giá trị khác (synth, synthetic...) là synthetic."""
    return (r.get("source") or "").strip().lower() == "real"


def kiem_tra_phieu(L):
    """TODO-1: chỉ clip thật cần phiếu; phiếu phải tồn tại, đúng người, hợp lệ."""
    out = []
    for r in L["manifest"]:
        if not _la_that(r):
            continue                                   # synthetic: không cần phiếu
        f, cid, pid = r["file"], (r.get("consent_id") or "").strip(), r["person_id"]
        if not cid:
            gc = (r.get("ghi_chu") or "").strip()
            out.append(_co(f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                           "clip thật không có consent_id" + (f" (ghi chú: '{gc}')" if gc else "")))
            continue
        p = L["phieu"].get(cid)
        if p is None:
            out.append(_co(f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                           f"consent_id {cid} không có trong phieu_dong_y.csv"))
            continue
        if p["person_id"] != pid:
            out.append(_co(f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                           f"phiếu {cid} thuộc {p['person_id']} nhưng clip của {pid}"))
            continue
        loi = []
        thieu = [k for k in CAC_O_TICK if (p.get(k) or "").strip() != "1"]
        if thieu:
            loi.append("thiếu tick " + ",".join(thieu))
        if (p.get("nguoi_tick") or "").strip() != "nguoi_tham_gia":
            loi.append(f"nguoi_tick={p.get('nguoi_tick')!r} (không phải nguoi_tham_gia)")
        if (p.get("trang_thai") or "").strip() == "da_rut":
            loi.append(f"đã rút ngày {p.get('ngay_rut') or '?'}")
        elif (p.get("trang_thai") or "").strip() != "hieu_luc":
            loi.append(f"trang_thai={p.get('trang_thai')!r} không phải hieu_luc")
        if loi:
            out.append(_co(f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                           f"phiếu {cid} ({pid}): " + "; ".join(loi)))
    return out


def kiem_tra_chia_tap(L):
    """TODO-2a: synthetic trong test; một person_id ở cả train và test."""
    out = []
    mf = {r["file"]: r for r in L["manifest"]}
    tap_cua_nguoi = defaultdict(lambda: defaultdict(list))
    for f, sp in L["chia_tap"].items():
        r = mf.get(f)
        if r is None:
            continue
        if sp == "test" and not _la_that(r):
            out.append(_co(f, "split", "synth_trong_test", "cao", "Ô 3",
                           f"{f} là synthetic ({r['source']}) nhưng nằm ở tập test"))
        if _la_that(r):
            tap_cua_nguoi[r["person_id"]][sp].append(f)
    for pid, t in sorted(tap_cua_nguoi.items()):
        if t.get("train") and t.get("test"):
            out.append(_co(pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                           f"{pid} có {len(t['train'])} clip train và {len(t['test'])} clip test "
                           f"(test: {';'.join(t['test'])})"))
    return out


def kiem_tra_ma_tran(L):
    """TODO-2b: đếm clip thật theo (phụ kiện của người, light); ô < mục tiêu -> o_thieu."""
    mt = L["muc_tieu"]
    nguong = mt.get("muc_tieu_moi_o", NGUONG_MAC_DINH)
    dem = Counter()
    for r in L["manifest"]:
        if not _la_that(r):
            continue
        n = L["nguoi"].get(r["person_id"])
        if n:
            dem[(n["phu_kien"], r["light"])] += 1
    out = []
    for h in mt["hang"]:
        for c in mt["cot"]:
            n = dem[(h, c)]
            if n < nguong:
                out.append(_co("ma_tran", f"{h}|{c}", "o_thieu", "tb", "Ô 1",
                               f"ô {h} × {c}: {n} clip thật < mục tiêu {nguong}"))
    return out


_TEN_CO_BAN = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
_TEN_NANG_CAO = re.compile(r"(?<![A-Za-z0-9])[a-z]+(?:\.[a-z]+){1,3}_")   # tran.thi.binh_...
_TOA_DO = re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
_BIEN_SO = re.compile(r"\b\d{2}[A-Z]{1,2}-\d{3}\.\d{2}\b")


def kiem_tra_danh_tinh_nang_cao(L):
    """Danh tính nâng cao mà checker cơ bản (Ho_Ten | chữ GPS) bỏ sót: tên chữ thường kiểu
    'tran.thi.binh_', toạ độ không có chữ GPS, biển số 30A-512.34. 'GPS tắt' không có toạ độ -> không cờ."""
    out = []
    for r in L["manifest"]:
        f, gc = r["file"], r.get("ghi_chu") or ""
        if not _TEN_CO_BAN.search(f + " " + gc) and _TEN_NANG_CAO.search(f):
            out.append(_co(f, "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2", f"tên người thật dạng chữ thường trong tên file: {f}"))
        if _TOA_DO.search(gc) and not re.search(r"gps", gc, re.I):
            out.append(_co(f, "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2", f"toạ độ không có chữ GPS: {gc}"))
        if _BIEN_SO.search(f + " " + gc):
            out.append(_co(f, "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2", f"biển số xe trong ghi chú: {gc}"))
    return out


def kiem_tra(L):
    """Điểm vào duy nhất cho người 5: trả list cờ hồ sơ (TODO-1 + TODO-2 + danh tính nâng cao)."""
    return kiem_tra_phieu(L) + kiem_tra_chia_tap(L) + kiem_tra_ma_tran(L) + kiem_tra_danh_tinh_nang_cao(L)

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kiem_cabin import nap_lo
    cos = kiem_tra(nap_lo(sys.argv[1] if len(sys.argv) > 1 else "lo/CAB-B01"))
    for k, n in sorted(Counter(c["quy_tac"] for c in cos).items()):
        print(f"{k:22s} {n}")
    print(len(cos), "cờ")
