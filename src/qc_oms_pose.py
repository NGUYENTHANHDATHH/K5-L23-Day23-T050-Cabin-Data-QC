"""qc_oms_pose.py — Người 4: QC OMS (TODO-6 mặt nạ dây an toàn Bài 2, TODO-7 pose 17 điểm Bài 4).

Gọi:    from qc_oms_pose import kiem_tra
        co = kiem_tra(L)      # L = nap_lo(lo) của kiem_cabin.py; trả về list dict
Mỗi dict có đúng 7 trường: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
(người 5 chuyển từng dict qua flag(**d)). Module không sửa trạng thái toàn cục.
Chạy riêng:  python src/qc_oms_pose.py lo/CAB-B01

Quy ước (Day 22 + README Day 23):
  - Mặt nạ seatbelt nối với person qua attributes.seat (cùng ảnh), part = diagonal | lap.
  - Pose: L = bên trái ảnh = số lẻ. Chỉ kiểm vai (6/7) và hông (12/13); cổ tay bắt chéo
    (khoanh tay) là hợp lệ nên KHÔNG kiểm.
  - can_review=true ở box trẻ là hàng chờ người phụ trách, không phải lỗi -> không cờ.
"""
import os
import sys
from collections import Counter, defaultdict

import numpy as np
from PIL import Image, ImageDraw

NGUONG_TRUNG = 0.30          # mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
CO_TAY = (10, 11)            # co_tay_R, co_tay_L
MOC_DAU = (1, 2, 3, 4, 5)
NGUONG_VISIBLE = 6
SCOPE_HOP_LE = "UNCERTAIN_SCOPE"


def _co(img, ann_ids, quy_tac, bai, chi_tiet, muc="cao"):
    vi_tri = "ann=" + ";".join(str(i) for i in ann_ids)
    return dict(phan="oms", doi_tuong=str(img), vi_tri=vi_tri, quy_tac=quy_tac,
                muc=muc, bai=bai, chi_tiet=chi_tiet)


def _kich_thuoc(L):
    return {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}


def _mat_na(seg, size):
    """Vẽ mọi polygon của segmentation COCO ra mảng bool (H, W)."""
    im = Image.new("1", size, 0)
    dr = ImageDraw.Draw(im)
    for poly in seg:
        if len(poly) >= 6:
            dr.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1)
    return np.array(im, dtype=bool)


def _tam_trong_box(bb, box):
    """Tâm bbox bb ([x, y, w, h]) nằm trong box ([x, y, w, h])."""
    cx, cy = bb[0] + bb[2] / 2, bb[1] + bb[3] / 2
    return box[0] <= cx <= box[0] + box[2] and box[1] <= cy <= box[1] + box[3]


def _visible(p):
    return p["x"] != "" and p["occluded"] == "0" and p["outside"] == "0"


def _tach_lop(L, anns):
    ten = L["ten_lop"]
    persons = [a for a in anns if ten[a["category_id"]] == "person"]
    belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
    return persons, belts


# =====================================================================
# TODO-6 · Bài 2 · mặt nạ dây an toàn
# =====================================================================
def kiem_tra_mat_na(L):
    out = []
    size = _kich_thuoc(L)
    for img, anns in sorted(L["anh"].items()):
        persons, belts = _tach_lop(L, anns)
        cheo_theo_ghe = defaultdict(list)
        for b in belts:
            at = b.get("attributes", {})
            if at.get("part") == "diagonal":
                cheo_theo_ghe[at.get("seat")].append(b)

        # a) belt=fastened mà ghế không có mặt nạ dây chéo.
        #    Bỏ qua 2 ca không phải "thiếu mặt nạ":
        #    - hai vai đều không Visible: không thấy dây -> là belt_khong_can_cu (belt sai), không phải mask thiếu;
        #    - có mặt nạ dây chéo nằm trong box người nhưng gán seat khác -> lỗi seat, không phải mask thiếu.
        cheo_tat_ca = [b for bs in cheo_theo_ghe.values() for b in bs]
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") != "fastened" or not at.get("seat") or cheo_theo_ghe.get(at["seat"]):
                continue
            pose = L["pose"].get(p["id"], {})
            if pose and not any(k in pose and _visible(pose[k]) for k in (6, 7)):
                continue
            if any(_tam_trong_box(b["bbox"], p["bbox"]) for b in cheo_tat_ca):
                continue
            out.append(_co(img, [p["id"]], "thieu_mat_na", "Bài 2",
                           f"{at['seat']} belt=fastened, vai Visible nhưng không có mặt nạ part=diagonal"))

        # b) cổ tay Visible nằm trong mặt nạ dây chéo cùng ghế -> mặt nạ phủ tay
        masks = {b["id"]: _mat_na(b["segmentation"], size[img]) for b in belts}
        for p in persons:
            seat = p.get("attributes", {}).get("seat")
            pose = L["pose"].get(p["id"], {})
            for b in cheo_theo_ghe.get(seat, []):
                m = masks[b["id"]]
                trong = []
                for k in CO_TAY:
                    r = pose.get(k)
                    if r is None or not _visible(r):
                        continue
                    x, y = int(float(r["x"])), int(float(r["y"]))
                    if 0 <= y < m.shape[0] and 0 <= x < m.shape[1] and m[y, x]:
                        trong.append(k)
                if trong:
                    out.append(_co(img, [b["id"], p["id"]], "mat_na_phu_tay", "Bài 2",
                                   f"cổ tay {trong} (Visible) của person {p['id']} nằm trong mặt nạ dây chéo "
                                   f"{b['id']} ({seat}); chỉ tô pixel dây nhìn thấy"))

        # c) hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
        ids = sorted(masks)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                nho = min(masks[a].sum(), masks[b].sum())
                if nho == 0:
                    continue
                giao = np.logical_and(masks[a], masks[b]).sum()
                if giao / nho > NGUONG_TRUNG:
                    out.append(_co(img, [a, b], "mat_na_trung", "Bài 2",
                                   f"mặt nạ {a} và {b} trùng {giao / nho:.0%} diện tích mặt nạ nhỏ hơn"))
    return out


# =====================================================================
# TODO-7 · Bài 4 · pose 17 điểm
# =====================================================================
def kiem_tra_pose(L):
    out = []
    for img, anns in sorted(L["anh"].items()):
        persons, _ = _tach_lop(L, anns)
        for p in persons:
            pid = p["id"]
            pose = L["pose"].get(pid)
            # a) person không có skeleton nào
            if not pose:
                out.append(_co(img, [pid], "thieu_pose", "Bài 4", "person không có dòng nào trong pose_points.csv"))
                continue
            # b) điểm vừa occluded vừa outside
            loi = sorted(k for k, r in pose.items() if r["occluded"] == "1" and r["outside"] == "1")
            if loi:
                out.append(_co(img, [pid], "pose_occ_out", "Bài 4", f"điểm {loi} vừa occluded=1 vừa outside=1"))
            # c) < 6 điểm Visible, còn mốc đầu, mà scope chưa ghi UNCERTAIN_SCOPE
            vis = [k for k, r in pose.items() if _visible(r)]
            scope = {r["scope"] for r in pose.values()} - {""}
            if len(vis) < NGUONG_VISIBLE and any(k in MOC_DAU for k in vis) and SCOPE_HOP_LE not in scope:
                out.append(_co(img, [pid], "pose_thieu_scope", "Bài 4",
                               f"chỉ {len(vis)}/17 điểm Visible mà scope={sorted(scope) or 'trống'}"))
            # d) L/R theo ảnh: vai và hông (số lẻ phải ở bên trái ảnh). Không kiểm cổ tay.
            dao = []
            for r_id, l_id in ((6, 7), (12, 13)):
                r, l = pose.get(r_id), pose.get(l_id)
                if r and l and r["x"] != "" and l["x"] != "" and float(l["x"]) >= float(r["x"]):
                    dao.append(f"x({l_id})={float(l['x']):.0f} >= x({r_id})={float(r['x']):.0f}")
            if dao:
                out.append(_co(img, [pid], "pose_dao_lr", "Bài 4", "đảo L/R theo ảnh: " + "; ".join(dao)))
    return out


def kiem_tra(L):
    """Điểm vào duy nhất cho người 5: trả list cờ OMS (TODO-6 + TODO-7)."""
    return kiem_tra_mat_na(L) + kiem_tra_pose(L)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kiem_cabin import nap_lo
    cos = kiem_tra(nap_lo(sys.argv[1] if len(sys.argv) > 1 else "lo/CAB-B01"))
    for k, n in sorted(Counter(c["quy_tac"] for c in cos).items()):
        print(f"{k:22s} {n}")
    for c in cos:
        print(" ", c["doi_tuong"], c["vi_tri"], c["quy_tac"], "-", c["chi_tiet"])
    print(len(cos), "cờ")
