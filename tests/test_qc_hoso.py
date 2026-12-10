import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import qc_hoso  # noqa: E402

KEYS = {"phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"}


def phieu(cid, pid, **kw):
    r = dict(consent_id=cid, person_id=pid, muc_dich="1", du_lieu="1", thoi_han="1", rut_lai="1",
             lien_he="1", don_vi="1", nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc", ngay_rut="")
    r.update(kw)
    return r


def mf(f, pid, cid, source="real", light="ngay", ghi_chu=""):
    return dict(file=f, person_id=pid, consent_id=cid, source=source, light=light, ghi_chu=ghi_chu)


def lo(manifest, phieus=(), chia=None, nguoi=None, muc=1):
    return {"manifest": manifest, "phieu": {p["consent_id"]: p for p in phieus},
            "chia_tap": chia or {}, "nguoi": nguoi or {},
            "muc_tieu": {"muc_tieu_moi_o": muc, "hang": ["kinh"], "cot": ["ngay"]}}


def rules(L, fn):
    return [c["quy_tac"] for c in fn(L)]


class PhieuTest(unittest.TestCase):
    def test_sai_cho_tung_loi(self):  # 5 ca SAI -> 5 cờ đúng mã
        P = [phieu("C1", "P1"), phieu("C2", "P2", trang_thai="da_rut", ngay_rut="2026-12-01"),
             phieu("C3", "P3", lien_he="0"), phieu("C4", "P4", nguoi_tick="nhan_vien")]
        M = [mf("a", "P0", ""), mf("b", "P0", "C99"), mf("c", "P9", "C1"), mf("d", "P2", "C2"),
             mf("e", "P3", "C3"), mf("f", "P4", "C4")]
        r = rules(lo(M, P), qc_hoso.kiem_tra_phieu)
        self.assertEqual(r, ["thieu_phieu", "phieu_khong_ton_tai", "phieu_sai_nguoi"] + ["phieu_khong_hop_le"] * 3)

    def test_dung_khong_co(self):  # ca ĐÚNG -> 0 cờ, gồm synthetic không phiếu
        M = [mf("a", "P1", "C1"), mf("s", "SYN-1", "", source="synth"), mf("g", "P1", "C1", ghi_chu="GPS tắt")]
        self.assertEqual(qc_hoso.kiem_tra_phieu(lo(M, [phieu("C1", "P1")])), [])

    def test_cau_truc_co(self):
        c = qc_hoso.kiem_tra_phieu(lo([mf("a", "P1", "")]))[0]
        self.assertEqual(set(c), KEYS)
        self.assertEqual((c["phan"], c["doi_tuong"], c["vi_tri"]), ("hoso", "a", "consent_id"))


class ChiaTapMaTranTest(unittest.TestCase):
    def test_synth_va_ro_ri(self):
        M = [mf("a", "P1", "C1"), mf("b", "P1", "C1"), mf("s", "SYN-1", "", source="synth")]
        L = lo(M, chia={"a": "train", "b": "test", "s": "test"})
        self.assertEqual(rules(L, qc_hoso.kiem_tra_chia_tap), ["synth_trong_test", "ro_ri_nguoi"])
        self.assertEqual(qc_hoso.kiem_tra_chia_tap(L)[1]["doi_tuong"], "P1")

    def test_dung_khong_co_co(self):
        M = [mf("a", "P1", "C1"), mf("b", "P2", "C2"), mf("s", "SYN-1", "", source="synth")]
        L = lo(M, chia={"a": "train", "b": "test", "s": "train"})
        self.assertEqual(qc_hoso.kiem_tra_chia_tap(L), [])

    def test_o_thieu_chi_dem_clip_that(self):
        M = [mf("a", "P1", "C1"), mf("s", "SYN-1", "", source="synth")]
        nguoi = {"P1": {"phu_kien": "kinh"}}
        c = qc_hoso.kiem_tra_ma_tran(lo(M, nguoi=nguoi, muc=2))
        self.assertEqual((c[0]["doi_tuong"], c[0]["vi_tri"], c[0]["quy_tac"]), ("ma_tran", "kinh|ngay", "o_thieu"))
        self.assertEqual(qc_hoso.kiem_tra_ma_tran(lo(M, nguoi=nguoi, muc=1)), [])


class DanhTinhTest(unittest.TestCase):
    def test_sai_va_dung(self):
        sai = [mf("tran.thi.binh_x.mp4", "P1", "C1"), mf("a", "P1", "C1", ghi_chu="bãi 21.0131, 105.7768"),
               mf("b", "P1", "C1", ghi_chu="xe 30A-512.34")]
        dung = [mf("cab_1.mp4", "P1", "C1", ghi_chu="GPS tắt khi thu"), mf("cab_2.mp4", "P1", "C1"),
                mf("Nguyen_Van_An.mp4", "P1", "C1")]  # ca cuối đã thuộc checker cơ bản
        self.assertEqual(rules(lo(sai), qc_hoso.kiem_tra_danh_tinh_nang_cao),
                         ["danh_tinh_ten_nang_cao", "danh_tinh_gps_nang_cao", "danh_tinh_bien_so"])
        self.assertEqual(qc_hoso.kiem_tra_danh_tinh_nang_cao(lo(dung)), [])


class LoThatTest(unittest.TestCase):
    def test_lo_luyen_khop_dap_an(self):
        from kiem_cabin import nap_lo
        from collections import Counter
        d = Counter(c["quy_tac"] for c in qc_hoso.kiem_tra(nap_lo(str(ROOT / "luyen" / "CAB-L01"))))
        self.assertEqual(d, {"phieu_khong_hop_le": 10, "thieu_phieu": 1, "synth_trong_test": 2,
                             "ro_ri_nguoi": 1, "o_thieu": 3})

    def test_lo_cham_so_luong(self):
        from kiem_cabin import nap_lo
        from collections import Counter
        d = Counter(c["quy_tac"] for c in qc_hoso.kiem_tra(nap_lo(str(ROOT / "lo" / "CAB-B01"))))
        self.assertEqual(d, {"phieu_khong_hop_le": 14, "phieu_sai_nguoi": 1, "thieu_phieu": 2,
                             "synth_trong_test": 3, "ro_ri_nguoi": 1, "o_thieu": 3,
                             "danh_tinh_ten_nang_cao": 1, "danh_tinh_gps_nang_cao": 1, "danh_tinh_bien_so": 1})


if __name__ == "__main__":
    unittest.main()
