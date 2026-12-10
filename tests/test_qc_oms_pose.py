"""Unit tests cho src/qc_oms_pose.py (TODO-6 mặt nạ, TODO-7 pose) + kiểm trên lô luyện CAB-L01."""
import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import qc_oms_pose as q  # noqa: E402

KEYS = {"phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"}
TEN = {1: "person", 2: "child_seat", 3: "item", 4: "seatbelt"}


def person(i, seat="S1", belt="fastened", bbox=(800, 400, 300, 380), age="adult"):
    return {"id": i, "category_id": 1, "bbox": list(bbox),
            "attributes": {"seat": seat, "age": age, "belt": belt}}


def mask(i, seat="S1", part="diagonal", poly=(900, 500, 1060, 500, 1060, 700, 900, 700)):
    xs, ys = poly[0::2], poly[1::2]
    return {"id": i, "category_id": 4, "segmentation": [list(poly)],
            "bbox": [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)],
            "attributes": {"seat": seat, "part": part}}


def pose(pts, scope=""):
    """pts: {point: (x, y, occluded, outside)}; mặc định đủ 17 điểm Visible, L (lẻ) bên trái ảnh."""
    base = {k: (850 + (0 if k % 2 else 200), 400 + 20 * k, "0", "0") for k in range(1, 18)}
    base[10] = (1080, 780, "0", "0")         # cổ tay R ngoài mặt nạ mặc định
    base[11] = (820, 780, "0", "0")
    base.update(pts)
    return {k: {"x": "" if v[0] is None else str(v[0]), "y": "" if v[1] is None else str(v[1]),
                "occluded": v[2], "outside": v[3], "scope": scope} for k, v in base.items()}


def lo(anns, poses):
    return {"coco": {"images": [{"id": 1, "width": 1280, "height": 800}]}, "ten_lop": TEN,
            "anh": {1: anns}, "pose": defaultdict(dict, poses)}


def rules(L):
    return sorted(c["quy_tac"] for c in q.kiem_tra(L))


class SaiCoY(unittest.TestCase):
    """5 ca SAI cố ý -> mỗi ca đúng 1 cờ đúng mã."""

    def test_1_thieu_mat_na(self):
        self.assertEqual(rules(lo([person(1)], {1: pose({})})), ["thieu_mat_na"])

    def test_2_mat_na_phu_tay(self):
        L = lo([person(1), mask(2)], {1: pose({10: (980, 600, "0", "0")})})
        c = q.kiem_tra(L)
        self.assertEqual([x["quy_tac"] for x in c], ["mat_na_phu_tay"])
        self.assertEqual(c[0]["vi_tri"], "ann=2;1")

    def test_3_mat_na_trung(self):
        self.assertEqual(rules(lo([person(1), mask(2), mask(3)], {1: pose({})})), ["mat_na_trung"])

    def test_4_pose(self):
        L = lo([person(1), mask(2), person(3, "S2", "unknown", (100, 400, 300, 380))],
               {1: pose({6: (850, 520, "0", "0"), 7: (1050, 540, "0", "0")})})      # 3: không có pose
        self.assertEqual(rules(L), ["pose_dao_lr", "thieu_pose"])

    def test_5_occ_out_va_scope(self):
        an = {k: (None, None, "0", "1") for k in range(6, 18)}
        an[14] = (900, 790, "1", "1")
        self.assertEqual(rules(lo([person(1, belt="unknown")], {1: pose(an)})),
                         ["pose_occ_out", "pose_thieu_scope"])


class DungHopLe(unittest.TestCase):
    """5 ca ĐÚNG/hợp lệ -> 0 cờ."""

    def test_1_day_du(self):
        self.assertEqual(q.kiem_tra(lo([person(1), mask(2), mask(3, part="lap",
                                    poly=(900, 710, 1040, 710, 1040, 725, 900, 725))], {1: pose({})})), [])

    def test_2_khoanh_tay(self):              # cổ tay bắt chéo là hợp lệ, không kiểm L/R cổ tay
        P = pose({10: (830, 760, "0", "0"), 11: (1090, 760, "0", "0")})
        self.assertEqual(q.kiem_tra(lo([person(1), mask(2)], {1: P})), [])

    def test_3_tay_bi_che_tren_day(self):     # cổ tay Occluded trong vùng dây -> không cờ phủ tay
        P = pose({10: (980, 600, "1", "0")})
        self.assertEqual(q.kiem_tra(lo([person(1), mask(2)], {1: P})), [])

    def test_4_scope_da_ghi(self):
        an = {k: (None, None, "0", "1") for k in range(6, 18)}
        self.assertEqual(q.kiem_tra(lo([person(1, belt="unknown")], {1: pose(an, "UNCERTAIN_SCOPE")})), [])

    def test_5_khong_thay_vai_hoac_seat_lech(self):
        # vai bị che hết: belt=fastened không có căn cứ (quy tắc khác), không phải thiếu mặt nạ
        che = pose({6: (850, 520, "1", "0"), 7: (1050, 520, "1", "0")})
        self.assertEqual(q.kiem_tra(lo([person(1)], {1: {**che, 6: {**che[6], "x": "1050"}, 7: {**che[7], "x": "850"}}})), [])
        # mặt nạ chéo nằm trong box người nhưng gán seat khác -> lỗi seat, không phải thiếu mặt nạ
        self.assertEqual(q.kiem_tra(lo([person(1, seat="S4"), mask(2, seat="S5")], {1: pose({})})), [])

    def test_cau_truc_co(self):
        c = q.kiem_tra(lo([person(1)], {1: pose({})}))[0]
        self.assertEqual(set(c), KEYS)
        self.assertEqual((c["phan"], c["doi_tuong"], c["vi_tri"]), ("oms", "1", "ann=1"))


class LoThat(unittest.TestCase):
    def test_lo_luyen_bat_du_khong_nham(self):
        from kiem_cabin import nap_lo
        from cham_report import cham, doc_bang, BAT_BUOC
        L = nap_lo(str(ROOT / "luyen" / "CAB-L01"))
        da = [r for r in doc_bang(ROOT / "luyen" / "dap_an_CAB-L01.csv",
                                  {"ma", "phan", "doi_tuong", "vi_tri", "loai", "la_loi", "mo_ta"})
              if r["phan"] == "oms"]
        _, _, bat, _, dung, nham, _, _, _ = cham(q.kiem_tra(L), da)
        self.assertEqual(dung[BAT_BUOC], 4)     # CAB-L01-021, 022, 023, 025
        self.assertEqual(nham[BAT_BUOC], 0)

    def test_lo_cham_so_luong(self):
        from kiem_cabin import nap_lo
        d = Counter(c["quy_tac"] for c in q.kiem_tra(nap_lo(str(ROOT / "lo" / "CAB-B01"))))
        self.assertEqual(d, {"thieu_mat_na": 1, "mat_na_trung": 1, "mat_na_phu_tay": 1, "pose_dao_lr": 1,
                             "pose_occ_out": 1, "pose_thieu_scope": 1, "thieu_pose": 1})


if __name__ == "__main__":
    unittest.main()
