from collections import defaultdict

from cabin_chuan import SKELETON


def _gop_frame(frames):
    values = sorted(set(int(frame) for frame in frames))
    result = []

    for frame in values:
        if not result or frame > result[-1][1] + 1:
            result.append([frame, frame])
        else:
            result[-1][1] = frame

    return result


def _flag(clip, position, rule, detail):
    return {
        "phan": "dms",
        "doi_tuong": str(clip),
        "vi_tri": position,
        "quy_tac": rule,
        "muc": "cao",
        "bai": "Bài 3",
        "chi_tiet": detail,
    }


def _mean_x(rows, point_ids):
    values = []

    for row in rows:
        point_id = int(row["point_id"])

        if point_id not in point_ids:
            continue

        if row["x"] == "" or row["outside"] == "1":
            continue

        values.append(float(row["x"]))

    if not values:
        return None

    return sum(values) / len(values)


def kiem_tra(L):
    errors = defaultdict(list)

    for (clip, frame), rows in sorted(L["diem"].items()):
        frame = int(frame)

        point_counts = defaultdict(int)

        for row in rows:
            point_id = int(row["point_id"])
            point_counts[point_id] += 1

        duplicate_ids = sorted(
            point_id
            for point_id, count in point_counts.items()
            if count > 1
        )

        if duplicate_ids:
            detail = (
                "point_id bị trùng: "
                + ",".join(str(point_id) for point_id in duplicate_ids)
            )

            errors[(clip, "trung_point_id", detail)].append(frame)

        existing_skeletons = {
            row["skeleton"]
            for row in rows
            if row["skeleton"]
        }

        missing_skeletons = sorted(
            skeleton
            for skeleton in SKELETON
            if skeleton not in existing_skeletons
        )

        if missing_skeletons:
            detail = (
                "thiếu skeleton: "
                + ",".join(missing_skeletons)
            )

            errors[(clip, "thieu_skeleton", detail)].append(frame)

        invalid_points = sorted(
            int(row["point_id"])
            for row in rows
            if row["occluded"] == "1"
            and row["outside"] == "1"
        )

        if invalid_points:
            detail = (
                "điểm vừa occluded vừa outside: "
                + ",".join(str(point_id) for point_id in invalid_points)
            )

            errors[(clip, "occ_va_out", detail)].append(frame)

        left_eye = _mean_x(rows, set(range(14, 22)))
        right_eye = _mean_x(rows, set(range(22, 30)))
        left_brow = _mean_x(rows, set(range(0, 5)))
        right_brow = _mean_x(rows, set(range(5, 10)))

        eye_reversed = (
            left_eye is not None
            and right_eye is not None
            and left_eye >= right_eye
        )

        brow_reversed = (
            left_brow is not None
            and right_brow is not None
            and left_brow >= right_brow
        )

        if eye_reversed or brow_reversed:
            detail = (
                "thứ tự trái/phải bị đảo theo ảnh; "
                "mattrai/longmaytrai phải có x nhỏ hơn "
                "matphai/longmayphai"
            )

            errors[(clip, "dao_trai_phai", detail)].append(frame)

    result = []

    for (clip, rule, detail), frames in sorted(errors.items()):
        for start, end in _gop_frame(frames):
            result.append(
                _flag(
                    clip,
                    f"{start}-{end}",
                    rule,
                    detail,
                )
            )

    return result

