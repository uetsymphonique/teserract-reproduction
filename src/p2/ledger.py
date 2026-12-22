"""Sổ cái kết quả — mỗi con số đi kèm nguồn gốc và cách tái sinh ra nó.

Với một đồ án quản lý dữ liệu thì đây không phải phụ lục: nó CHÍNH LÀ nội dung.
Chín phát hiện về P2 đều có dạng "bài báo công bố X, ta đo được Y". Lời đó chỉ
đáng tin nếu Y truy được về tận lệnh đã sinh ra nó — đúng thứ mà P2 thiếu và là
lý do chúng tôi phải đoán mò suốt (top-10k không khai báo, φ* không gieo hạt,
Bảng 3 giấu n_train, hàm vẽ Hình 13 bị comment).

Mỗi dòng sổ cái gồm:
    artifact · model · quantity · ours · paper · delta · status · source · command

`status`:
    khop        — trong dung sai
    lech        — ngoài dung sai
    khong_so    — bài báo không công bố con số tương ứng
    thieu       — chưa chạy
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from p2 import config, reference

__all__ = ["Row", "collect", "to_markdown"]

TOL_AUT = 0.05          # cùng ngưỡng đã dùng cho Bảng 1


@dataclass
class Row:
    artifact: str
    model: str
    quantity: str
    ours: float | str | None
    paper: float | str | None
    source: str
    command: str
    delta: float | None = None
    status: str = ""
    note: str = ""

    def finish(self) -> "Row":
        if self.status:
            return self
        if self.paper is None:
            self.status = "khong_so"
        elif isinstance(self.ours, (int, float)) and isinstance(
                self.paper, (int, float)):
            self.delta = round(float(self.ours) - float(self.paper), 4)
            self.status = "khop" if abs(self.delta) <= TOL_AUT else "lech"
        return self


def _res(name: str) -> Path:
    return config.RESULTS_DIR / name


def _load_json(name: str):
    p = _res(name)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _load_csv(name: str):
    p = _res(name)
    return pd.read_csv(p) if p.exists() else None


def _aut(metrics: dict, metric: str = "f1") -> float:
    from tesseract import metrics as tm
    return float(tm.aut(metrics, metric))


def _missing(artifact, model, quantity, source, command) -> Row:
    return Row(artifact, model, quantity, None, None, source, command,
               status="thieu", note="chưa chạy")


# ======================================================================
#  Từng hiện vật một. Mỗi hàm trả về list[Row].
# ======================================================================
def _fig1() -> list[Row]:
    cmd = "experiments/exp02_dataset_overview.py"
    d = _load_csv("fig1-distribution.csv")
    if d is None:
        return [_missing("Hình 1", "—", "thành phần tập dữ liệu",
                         "fig1-distribution.csv", cmd)]
    src = "fig1-distribution.csv"
    return [
        Row("Hình 1", "—", "tổng số mẫu", int(d.total.sum()),
            reference.EXPECTED_N_SAMPLES, src, cmd),
        Row("Hình 1", "—", "số malware", int(d.malware.sum()),
            reference.EXPECTED_N_MALWARE, src, cmd),
        Row("Hình 1", "—", "số goodware", int(d.goodware.sum()),
            reference.EXPECTED_N_GOODWARE, src, cmd),
        Row("Hình 1", "—", "tỉ lệ mw trung bình/tháng",
            round(float(d.mw_rate.mean()), 4), 0.10, src, cmd),
        Row("Hình 1", "—", "số tháng", len(d), 60, src, cmd),
    ]


def _fig2() -> list[Row]:
    cmd = "experiments/exp01_decay_and_tau.py --top-k {10000|none}"
    rows = []
    full = _load_json("exp01-drebin-full.json")
    topk = _load_json("exp01-drebin-top10000.json")
    if full and topk:
        a_full, a_top = _aut(full["metrics"]), _aut(topk["metrics"])
        rows += [
            Row("Hình 2a", "drebin", "AUT(F1,48m) toàn bộ đặc trưng",
                round(a_full, 4), None, "exp01-drebin-full.json", cmd,
                note="bài không tách riêng AUT cho panel này"),
            Row("Hình 2b", "drebin", "AUT(F1,48m) top-10k",
                round(a_top, 4), reference.PAPER_AUT_F1_48M["drebin"],
                "exp01-drebin-top10000.json", cmd),
            Row("Hình 2", "drebin", "chênh lệch do chọn top-10k",
                round(a_top - a_full, 4), None, "— (dẫn xuất)", cmd,
                note="PHÁT HIỆN 1: chú thích hình không nói đã chọn đặc trưng"),
        ]
    dd = _load_json("exp01-deepdrebin-top10000.json")
    ddf = _load_json("exp01-deepdrebin-full.json")
    if ddf:
        rows.append(Row("Hình 2c", "deepdrebin", "AUT(F1,48m) toàn bộ đặc trưng",
                        round(_aut(ddf["metrics"]), 4), None,
                        "exp01-deepdrebin-full.json", cmd,
                        note="lớp đầu 531.459.400 tham số; chạy CPU 16 luồng, 2h18"))
    else:
        rows.append(Row("Hình 2c", "deepdrebin", "AUT(F1,48m) toàn bộ đặc trưng",
                        None, None, "—", cmd, status="thieu",
                        note="lớp đầu 531 triệu tham số; chưa chạy"))
    if dd:
        rows.append(Row("Hình 2d", "deepdrebin", "AUT(F1,48m) top-10k",
                        round(_aut(dd["metrics"]), 4),
                        reference.PAPER_AUT_F1_48M["deepdrebin"],
                        "exp01-deepdrebin-top10000.json", cmd))
    if dd and ddf:
        rows.append(Row("Hình 2", "deepdrebin", "chênh lệch do chọn top-10k",
                        round(_aut(dd["metrics"]) - _aut(ddf["metrics"]), 4), None,
                        "— (dẫn xuất)", cmd,
                        note="PHÁT HIỆN 1 (mạnh hơn ở deepdrebin): gấp 3x mức của drebin"))
    return rows


def _trend_rows(artifact, model, csv, cmd, checks) -> list[Row]:
    d = _load_csv(csv)
    if d is None:
        return [_missing(artifact, model, "xu hướng", csv, cmd)]
    out = []
    for label, ok in checks(d):
        out.append(Row(artifact, model, label, "đúng" if ok else "SAI",
                       "đúng", csv, cmd,
                       status="khop" if ok else "lech"))
    return out


def _fig3(model) -> list[Row]:
    cmd = f"experiments/exp03_spatial_bias.py --model {model}"

    def checks(d):
        d = d.sort_values("mw_rate_test")
        yield "Precision(mw) tăng theo %mw test", d.precision.iloc[-1] > d.precision.iloc[0]
        yield "F1(mw) phồng theo %mw test", d.f1.iloc[-1] > d.f1.iloc[0]
        yield "Precision(gw) giảm theo %mw test", d.precision_n.iloc[-1] < d.precision_n.iloc[0]
        # Recall KHÔNG phụ thuộc số mẫu âm, nên phải bất biến — nhưng chỉ
        # trong nhóm các tỉ lệ giữ NGUYÊN tập dương. Ép test về đúng 10% buộc
        # phải bỏ bớt cả malware (tỉ lệ tự nhiên đã ~10,0%), nên mốc 10% có
        # tập dương khác và recall lệch 0,0004. So cả 5 mốc là so sai.
        for n_pos, grp in d.groupby("p"):
            if len(grp) > 1:
                yield (f"Recall(mw) bất biến khi giữ nguyên {int(n_pos):,} mw "
                       f"({len(grp)} mốc)", grp.recall.std() == 0.0)
    return _trend_rows("Hình 3", model, f"fig3-{model}.csv", cmd, checks)


def _fig4() -> list[Row]:
    cmd = "experiments/exp09_motivating.py"

    def checks(d):
        d = d.sort_values("mw_rate_train")
        yield "Recall(mw) tăng theo %mw train", d.recall_mw.iloc[-1] > d.recall_mw.iloc[0]
        yield "Precision(mw) giảm theo %mw train", d.precision_mw.iloc[-1] < d.precision_mw.iloc[0]
    return _trend_rows("Hình 4", "svm-2d", "fig4-motivating.csv", cmd, checks)


def _fig5(model) -> list[Row]:
    cmd = f"experiments/exp03_spatial_bias.py --model {model}"

    def checks(d):
        for ts, sub in d.groupby("mw_rate_test"):
            sub = sub.sort_values("mw_rate_train")
            yield (f"Recall(mw) tăng theo %mw train (test {ts:.0%})",
                   sub.recall.iloc[-1] > sub.recall.iloc[0])
            yield (f"Precision(mw) giảm theo %mw train (test {ts:.0%})",
                   sub.precision.iloc[-1] < sub.precision.iloc[0])
    return _trend_rows("Hình 5", model, f"fig5-{model}.csv", cmd, checks)


def _table2(model) -> list[Row]:
    cmd = f"experiments/exp01_decay_and_tau.py --model {model} --top-k 10000"
    src = f"exp01-{model}-top10000.json"
    d = _load_json(src)
    if d is None:
        return [_missing("Bảng 2", model, "AUT theo τ", src, cmd)]
    from tesseract import metrics as tm
    hits = tot = 0
    for tau, ref in reference.PAPER_TABLE2.items():
        got = tm.aut_with_observation_window(d["metrics"], "f1", tau)
        for a, b in zip(got, ref[model]):
            tot += 1
            hits += abs(float(a) - b) <= 0.02
    rows = [Row("Bảng 2", model, "số ô khớp (±0,02)", f"{hits}/{tot}",
                f"{tot}/{tot}", src, cmd,
                status="khop" if hits == tot else "lech")]
    rows.append(Row("Hình 6", model, "AUT(F1,48m)", round(_aut(d["metrics"]), 4),
                    reference.PAPER_AUT_F1_48M[model], src, cmd))
    return rows


def _table1(model) -> list[Row]:
    cmd = f"experiments/exp04_table1.py --model {model}"
    src = f"table1-{model}.csv"
    d = _load_csv(src)
    if d is None:
        return [_missing("Bảng 1", model, "F1 lớp malware", src, cmd)]
    rows = []
    for setting, sub in d.groupby("setting"):
        ok = int((sub["diff"].abs() <= TOL_AUT).sum())
        rows.append(Row("Bảng 1", model, f"ô khớp — {setting}",
                        f"{ok}/{len(sub)}", f"{len(sub)}/{len(sub)}", src, cmd,
                        status="khop" if ok == len(sub) else "lech"))
    ok = int((d["diff"].abs() <= TOL_AUT).sum())
    rows.append(Row("Bảng 1", model, "ô khớp — TỔNG", f"{ok}/{len(d)}",
                    f"{len(d)}/{len(d)}", src, cmd,
                    status="khop" if ok == len(d) else "lech",
                    note="ô Ts90/Tr90 temporally_inconsistent: PHÁT HIỆN 3, "
                         "nhiều khả năng lỗi in trong bài"))
    return rows


def _table3_fig7(model) -> list[Row]:
    cmd = f"experiments/exp05_algorithm1.py --model {model} --part tune table3 fig7"
    src = f"table3-{model}.csv"
    d = _load_csv(src)
    if d is None:
        return [_missing("Bảng 3", model, "AUT sau tinh chỉnh", src, cmd)]
    rows = []
    for _, r in d.iterrows():
        rows.append(Row("Bảng 3", model, f"AUT(F1,48m) @ {r['label']}",
                        r["f1_48"], r["f1_48_paper"], src, cmd))
    rows.append(Row("Bảng 3", model, "n_train @ φ*_F1", int(
        d[d.label == "φ*_F1"].n_train.iloc[0]), None, src, cmd,
        note="PHÁT HIỆN 7: Bảng 3 của P2 không có cột n_train"))
    # Hình 7: trước/sau cho từng kịch bản
    for year, panel in ((2014, "a/d"), (2015, "b/e"), (2016, "c/f")):
        b = _load_json(f"exp05-{model}-tr{year}-sigma.json")
        t = _load_json(f"exp05-{model}-tr{year}-phi_f1.json")
        if not (b and t):
            continue
        n = 48 if year == 2014 else 24
        sl = lambda m: {k: list(v)[:n] for k, v in m.items()}
        gain = _aut(sl(t["metrics"])) - _aut(sl(b["metrics"]))
        rows.append(Row(f"Hình 7{panel}", model,
                        f"ΔAUT(F1,{n}m) sau tinh chỉnh", round(gain, 4),
                        None, f"exp05-{model}-tr{year}-*.json", cmd,
                        note="P2 nói cả 6 panel đều cải thiện"))
    return rows


def _fig10_11(model) -> list[Row]:
    cmd = f"experiments/exp07_delay.py --model {model}"
    rows = []
    inc = _load_json(f"exp07-{model}-incremental.json")
    if inc:
        rows.append(Row("Hình 10", model, "AUT(F1,48m) huấn luyện lại hằng tháng",
                        round(_aut(inc["metrics"]), 4),
                        reference.PAPER_AUT_INCREMENTAL[model],
                        f"exp07-{model}-incremental.json", cmd))
    else:
        rows.append(_missing("Hình 10", model, "AUT(F1,48m)",
                             f"exp07-{model}-incremental.json", cmd))
    d = _load_csv(f"fig11-{model}.csv")
    if d is None:
        rows.append(_missing("Hình 11", model, "AUT theo % gán nhãn",
                             f"fig11-{model}.csv", cmd))
    else:
        # Chú thích Hình 11 không in số, nhưng BẢNG 4 in — đây là cùng một
        # thực nghiệm dưới hai cách trình bày. Lần kiểm kê đầu bỏ sót Bảng 4
        # nên mười dòng này từng bị gán sai là `khong_so`.
        _T4_KEY = {"0%": "No update", "1%": "AL: 1%", "5%": "AL: 5%",
                   "10%": "AL: 10%", "25%": "AL: 25%"}
        for _, r in d.iterrows():
            key = _T4_KEY.get(str(r["rate"]))
            paper = (reference.PAPER_TABLE4[key]["aut"].get((model, 48, "sigma"))
                     if key else None)
            rows.append(Row("Hình 11", model, f"AUT(F1,48m) @ {r['rate']}/tháng",
                            r["f1"], paper, f"fig11-{model}.csv", cmd,
                            note="số bài báo lấy từ Bảng 4 (hình không in số)"))
    return rows


def _fig12() -> list[Row]:
    cmd = "experiments/exp08_rejection.py --model drebin"
    d = _load_csv("fig12-drebin-sweep.csv")
    if d is None:
        return [_missing("Hình 12", "drebin", "AUT khi từ chối",
                         "fig12-drebin-sweep.csv", cmd)]
    rows = []
    for _, r in d.iterrows():
        rows.append(Row("Hình 12", "drebin",
                        f"AUT(F1) phần giữ lại @ từ chối {r['reject_rate']:.0%}",
                        r["aut_f1_keep"], None, "fig12-drebin-sweep.csv", cmd,
                        note="P2 không công bố ngưỡng; ta dùng phân vị"))
    rows.append(Row("Hình 12", "deepdrebin", "AUT(F1) phần giữ lại", None, None,
                    "—", cmd, status="thieu",
                    note="cần NCM từ SoftMax; P2 không nêu công thức"))
    return rows


def _fig13() -> list[Row]:
    cmd = "experiments/exp06_cumulative.py"
    d = _load_csv("fig13-cumulative.csv")
    if d is None:
        return [_missing("Hình 13", "—", "AUT_cml", "fig13-cumulative.csv", cmd)]
    rows = []
    for _, r in d[d.metric == "f1"].iterrows():
        rows.append(Row("Hình 13", r["model"], "AUT_cml(F1,48m)", r["aut_cml"],
                        None, "fig13-cumulative.csv", cmd,
                        note=f"ước lượng điểm {r['aut_pnt']:.4f}; "
                             f"PHÁT HIỆN 8: hàm này bị comment trong mã gốc"))
    return rows


def _ember() -> list[Row]:
    """Hai hình EMBER. Tách thành HAI dòng, không gộp "Hình 8/9".

    Gộp lại thì `check_coverage` thấy một hiện vật thay vì hai, và tỉ lệ tái
    lập âm thầm tốt lên một bậc. Mỗi hiện vật của bài phải có dòng của riêng
    nó, kể cả khi lý do thiếu là chung.
    """
    why = ("P2 dùng 255.499 gw / 148.231 mw; lọc theo năm cho 725.652 / "
           "800.000. Bài không nêu công thức lấy mẫu con")
    return [Row("Hình 8", "ember", "AUT(F1) — suy giảm theo thời gian",
                None, None, "—", "— (không chạy được)",
                status="thieu", note=why),
            Row("Hình 9", "ember", "AUT(F1) — ước lượng tích luỹ",
                None, None, "—", "— (không chạy được)",
                status="thieu", note=why)]


def _exp10() -> list[Row]:
    """Hình 14 — thực nghiệm mở rộng, không có đối ứng trong P2.

    Mọi dòng ở đây là `khong_so` theo đúng nghĩa: bài báo không đo thứ này,
    nên không có con số để đối chiếu. Đó chính là nội dung của phát hiện.
    """
    cmd = "experiments/exp10_timestamp_axis.py --part probe runs"
    d = _load_csv("exp10-drebin-compare.csv")
    if d is None:
        return [_missing("Hình 14", "drebin", "AUT theo trục thời gian",
                         "exp10-drebin-compare.csv", cmd)]
    desc = {"dex": "trục dex_date (lựa chọn của P2)",
            "vts": "trục vt_scan_date (thời điểm quan sát)",
            "dexctl": "trục dex_date, train hạ mẫu khớp vts"}
    rows, by = [], {r["nhanh"]: r for _, r in d.iterrows()}
    for k, r in by.items():
        rows.append(Row("Hình 14", "drebin", f"AUT(F1,48m) — {k}",
                        float(r["aut_f1"]), None, "exp10-drebin-compare.csv",
                        cmd, note=f"{desc[k]}; train {int(r['n_train']):,} "
                                  f"mẫu, mw {float(r['mw_train']):.1%}"))
    if {"dex", "vts", "dexctl"} <= by.keys():
        tot = float(by["vts"]["aut_f1"]) - float(by["dex"]["aut_f1"])
        size = float(by["dexctl"]["aut_f1"]) - float(by["dex"]["aut_f1"])
        axis = float(by["vts"]["aut_f1"]) - float(by["dexctl"]["aut_f1"])
        rows.append(Row("Hình 14", "drebin", "ΔAUT tổng (dex -> vts)",
                        round(tot, 4), None, "exp10-drebin-compare.csv", cmd,
                        note="cả hai trục đều THOẢ C1"))
        rows.append(Row("Hình 14", "drebin", "ΔAUT do cỡ tập train",
                        round(size, 4), None, "exp10-drebin-compare.csv", cmd,
                        note=f"{size / tot:.1%} tổng lệch"))
        rows.append(Row("Hình 14", "drebin", "ΔAUT do RIÊNG trục thời gian",
                        round(axis, 4), None, "exp10-drebin-compare.csv", cmd,
                        note=f"{axis / tot:.1%} tổng lệch; đã khử cỡ train và "
                             f"tỉ lệ mw. PHÁT HIỆN 10: C1 không xác định duy "
                             f"nhất một phép chia"))
    return rows


# ----------------------------------------------------------------------
#  Bảng 4 — so sánh hiệu năng/chi phí các phương pháp trì hoãn suy giảm.
#
#  Bảng này bị bỏ sót trong kiểm kê đầu (đếm 3 bảng thay vì 4). Hệ quả: 10
#  dòng của Hình 11 từng bị gán `khong_so` với ghi chú "bài không công bố
#  số" — SAI, Bảng 4 công bố đúng những số đó. Collector này sửa lại.
#
#  Ba nhóm dòng, mỗi nhóm kiểm một thứ khác nhau:
#    AUT — hiệu năng, ở hai cửa sổ τ (48m và 24m) × hai chế độ φ
#    Lc  — chi phí gán nhãn; kiểm được chính xác vì nó chỉ là phép đếm
#    Qc  — chi phí cách ly
# ----------------------------------------------------------------------

# Phương pháp -> tên file kết quả (chỗ {m} là mô hình, {phi} là chế độ).
_T4_FILES = {
    "No update":    "exp01-{m}-top10000",
    "AL: 1%":       "exp07-{m}-al1",
    "AL: 5%":       "exp07-{m}-al5",
    "AL: 10%":      "exp07-{m}-al10",
    "AL: 25%":      "exp07-{m}-al25",
    "Inc. retrain": "exp07-{m}-incremental",
}
# Nhánh φ* chạy bởi exp11; tên file khác hẳn nên tách bảng riêng.
_T4_FILES_PHISTAR = {
    "No update":    "exp11-{m}-phistar-noupdate",
    "AL: 1%":       "exp11-{m}-phistar-al1",
    "AL: 5%":       "exp11-{m}-phistar-al5",
    "AL: 10%":      "exp11-{m}-phistar-al10",
    "AL: 25%":      "exp11-{m}-phistar-al25",
    "Inc. retrain": "exp11-{m}-phistar-incremental",
}


def _aut_tau(metrics: dict, tau: int) -> float | None:
    """AUT(F1, tau tháng) — tích phân trên tau kỳ ĐẦU TIÊN.

    Không gọi `tesseract.metrics.aut` được vì hàm đó luôn lấy trọn chuỗi.
    Cắt rồi tích phân là đúng định nghĩa §4.2 của AUT có cửa sổ quan sát τ.
    """
    f1 = metrics.get("f1")
    if not f1 or len(f1) < tau:
        return None
    a = np.asarray(f1[:tau], dtype=float)
    return float(np.trapezoid(a, dx=1) / (len(a) - 1))


def _table4() -> list[Row]:
    rows: list[Row] = []
    cmd_sig = "experiments/exp07_delay.py (φ=σ̂)"
    cmd_phi = "experiments/exp11_table4.py --model {m} (φ=φ*_F1)"

    for meth, spec in reference.PAPER_TABLE4.items():
        for phi, files, cmd in (("sigma", _T4_FILES, cmd_sig),
                                ("phistar", _T4_FILES_PHISTAR, cmd_phi)):
            if meth not in files:          # hai dòng Rejection xử lý riêng
                continue
            for m in ("drebin", "deepdrebin"):
                fname = files[meth].format(m=m) + ".json"
                d = _load_json(fname)
                for tau in (48, 24):
                    paper = spec["aut"].get((m, tau, phi))
                    if paper is None:
                        continue
                    q = f"{meth} — AUT(F1,{tau}m) @ φ={'σ̂' if phi=='sigma' else 'φ*_F1'}"
                    if d is None:
                        rows.append(Row("Bảng 4", m, q, None, paper,
                                        "—", cmd.format(m=m), status="thieu",
                                        note="chưa chạy"))
                        continue
                    v = _aut_tau(d["metrics"], tau)
                    rows.append(Row("Bảng 4", m, q, round(v, 4) if v is not None else None,
                                    paper, fname, cmd.format(m=m)))

        # --- Lc: chi phí gán nhãn. Chỉ kiểm ở nhánh σ̂ (nhãn không đổi theo φ).
        if meth in _T4_FILES and spec["lc"]["drebin"]:
            d = _load_json(_T4_FILES[meth].format(m="drebin") + ".json")
            if d:
                tt = d["metrics"]["train_tot"]
                lc = int(round(tt[-1] - tt[0]))
                paper_lc = spec["lc"]["drebin"]
                rows.append(Row("Bảng 4", "drebin", f"{meth} — Lc(48m) số nhãn",
                                lc, paper_lc, _T4_FILES[meth].format(m="drebin") + ".json",
                                cmd_sig,
                                note="PHÁT HIỆN 11: bài tính cả nhãn của kỳ 48, "
                                     "vốn không có kỳ sau để dùng"))
    return rows


def _table4_rejection() -> list[Row]:
    """Hai dòng Rejection của Bảng 4, sau khi exp11 --part rejection sửa baseline.

    exp08 huấn luyện bộ phân lớp triển khai trên 8 tháng (4 tháng còn lại để
    hiệu chuẩn ICE) nên baseline không-từ-chối chỉ 0,4054 trong khi "No update"
    của Bảng 4 là 0,496 — lệch 0,09, LỚN HƠN chính hiệu ứng đang đo. exp11 dùng
    hiệu chuẩn chéo 4 fold: mô hình triển khai thấy trọn 12 tháng, baseline về
    0,4962. Chỉ sau đó cột AUT mới có nghĩa khi đặt cạnh bài báo.

    Qc của ta không rơi đúng Qc bài báo (ngưỡng p-value là bậc thang), nên AUT
    được NỘI SUY tuyến tính theo Qc. Nếu Qc mục tiêu nằm ngoài lưới quét thì
    bỏ qua, không ngoại suy.
    """
    rows: list[Row] = []
    cmd = "experiments/exp11_table4.py --part rejection --model drebin"
    for mode, key in (("sigma", "Rejection (sigma)"),
                      ("phistar", "Rejection (phistar)")):
        src = f"table4-rejection-drebin-{mode}.csv"
        d = _load_csv(src)
        if d is None:
            rows.append(_missing("Bảng 4", "drebin", f"{key} — AUT @ Qc bài báo",
                                 src, cmd))
            continue
        d = d.sort_values("Qc")
        tgt = reference.PAPER_TABLE4[key]["qc"]["drebin"]
        base = float(d.aut48_norej.iloc[0])
        paper_base = reference.PAPER_TABLE4["No update"]["aut"][("drebin", 48, mode)]
        rows.append(Row("Bảng 4", "drebin",
                        f"{key} — baseline không-từ-chối AUT(F1,48m)",
                        round(base, 4), paper_base, src, cmd,
                        note="mốc để biết dòng Rejection có so được hay không"))
        if not (d.Qc.min() <= tgt <= d.Qc.max()):
            rows.append(Row("Bảng 4", "drebin", f"{key} — AUT @ Qc={tgt:,}",
                            None, None, src, cmd, status="thieu",
                            note=f"Qc mục tiêu ngoài lưới quét "
                                 f"({int(d.Qc.min()):,}..{int(d.Qc.max()):,})"))
            continue
        for tau in (48, 24):
            paper = reference.PAPER_TABLE4[key]["aut"].get(("drebin", tau, mode))
            if paper is None:
                continue
            v = float(np.interp(tgt, d.Qc, d[f"aut{tau}_keep"]))
            rows.append(Row("Bảng 4", "drebin",
                            f"{key} — AUT(F1,{tau}m) @ Qc={tgt:,}",
                            round(v, 4), paper, src, cmd,
                            note="nội suy tuyến tính theo Qc"))

    # Luận điểm văn bản tr.21: φ* cho phép cách ly ÍT HƠN hai phần ba mà vẫn
    # cải thiện. Đây là một mệnh đề so sánh, kiểm được bằng hai đường cong.
    ds_ = _load_csv("table4-rejection-drebin-sigma.csv")
    df_ = _load_csv("table4-rejection-drebin-phistar.csv")
    if ds_ is not None and df_ is not None:
        ds_, df_ = ds_.sort_values("Qc"), df_.sort_values("Qc")
        qs = reference.PAPER_TABLE4["Rejection (sigma)"]["qc"]["drebin"]
        qf = reference.PAPER_TABLE4["Rejection (phistar)"]["qc"]["drebin"]
        if ds_.Qc.min() <= qs <= ds_.Qc.max() and df_.Qc.min() <= qf <= df_.Qc.max():
            a_s = float(np.interp(qs, ds_.Qc, ds_.aut48_keep))
            a_f = float(np.interp(qf, df_.Qc, df_.aut48_keep))
            rows.append(Row("Bảng 4", "drebin",
                            "ΔAUT khi chuyển σ̂→φ* ở dòng Rejection (Qc −63%)",
                            round(a_f - a_s, 4), 0.021,
                            "table4-rejection-drebin-{sigma,phistar}.csv", cmd,
                            note="PHÁT HIỆN 13: bài nói φ* cách ly ít hơn 2/3 mà "
                                 "VẪN tốt hơn (+0,021); ta đo được KÉM hơn"))

    for m, key in (("deepdrebin", "Rejection (sigma)"),
                   ("deepdrebin", "Rejection (phistar)")):
        rows.append(Row("Bảng 4", m, f"{key} — AUT/Qc", None,
                        reference.PAPER_TABLE4[key]["qc"][m], "—", cmd,
                        status="thieu",
                        note="cần NCM từ SoftMax; P2 không nêu công thức"))
    return rows


# ======================================================================
#  Kiểm kê hiện vật — và vì sao nó phải tồn tại
#
#  Bảng 4 của P2 bị bỏ sót suốt nhiều lượt báo cáo. Nguyên nhân không phải
#  bất cẩn một lần: `collect()` trước đây gọi tay một danh sách hàm, nên một
#  hiện vật KHÔNG có hàm thu thập thì đơn giản là không xuất hiện — không lỗi,
#  không cảnh báo, không dòng nào trong sổ cái. Thiếu sót im lặng.
#
#  INVENTORY là mệnh đề độc lập: "P2 có đúng 17 hiện vật này". Nó được đọc từ
#  mục lục bài báo, không từ mã. `collect()` đối chiếu hai bên và **ném lỗi**
#  nếu lệch. Thêm một hiện vật vào kiểm kê mà quên viết collector thì sổ cái
#  không sinh ra được — đúng hành vi mong muốn.
#
#  Đây là bản rút gọn có chủ ý của phương án "mỗi thực nghiệm tự khai báo dòng
#  của nó". Phương án đầy đủ phải sửa cả 11 script và chỉ đổi *chỗ đặt* mã;
#  nó không sửa được lỗi đã xảy ra. Lỗi đã xảy ra là **không ai so danh sách
#  hiện vật của bài với danh sách collector**, và 40 dòng dưới đây sửa đúng nó.
# ======================================================================

#: 13 hình + 4 bảng. Khoá là tiền tố `artifact` mà các Row dùng.
INVENTORY: dict[str, str] = {
    "Hình 1":  "phân bố tập dữ liệu theo thời gian (§2.3)",
    "Hình 2":  "suy giảm theo thời gian, 4 panel toàn-đặc-trưng / top-10k (§2.4)",
    "Hình 3":  "thiên lệch không gian — quét tỉ lệ mw tập TEST (§3.1)",
    "Hình 4":  "ví dụ động cơ, SVM tuyến tính 2 đặc trưng (§3)",
    "Hình 5":  "thiên lệch không gian — quét tỉ lệ mw tập TRAIN (§3.1)",
    "Hình 6":  "suy giảm theo thời gian ở δ = φ = 10% (§4.4)",
    "Hình 7":  "trước/sau Thuật toán 1, 6 panel (§4.4)",
    "Hình 8":  "EMBER — suy giảm theo thời gian (§5.1)",
    "Hình 9":  "EMBER — ước lượng tích luỹ (§5.1)",
    "Hình 10": "huấn luyện lại tăng dần (§6.1)",
    "Hình 11": "học chủ động theo độ bất định (§6.1)",
    "Hình 12": "từ chối bằng TRANSCENDENT (§6.1)",
    "Hình 13": "bản tích luỹ của Hình 6 (Phụ lục A.3)",
    "Bảng 1":  "bốn kịch bản thiên lệch × 8 cột (§3.2)",
    "Bảng 2":  "AUT theo cửa sổ quan sát τ (§4.2)",
    "Bảng 3":  "AUT sau Thuật toán 1 (§4.4)",
    "Bảng 4":  "so sánh hiệu năng/chi phí các phương pháp trì hoãn (§6.1)",
}

#: Hiện vật của RIÊNG chúng tôi, không có trong P2. Tách khỏi INVENTORY để
#: không bao giờ bị đếm lẫn vào tỉ lệ tái lập.
EXTRA_ARTIFACTS: dict[str, str] = {
    "Hình 14": "hai trục thời gian — exp10, không có trong P2",
}


def _artifact_key(name: str) -> str:
    """'Hình 2c' -> 'Hình 2'. Panel con thuộc về hiện vật mẹ."""
    import re
    m = re.match(r"(Hình|Bảng)\s*(\d+)", name)
    return f"{m.group(1)} {m.group(2)}" if m else name


def check_coverage(df: pd.DataFrame) -> None:
    """Khẳng định mỗi hiện vật trong kiểm kê đều có ít nhất một dòng.

    Ném `AssertionError` chứ không in cảnh báo: một sổ cái thiếu hiện vật mà
    vẫn sinh ra được thì chính nó trở thành nguồn của con số sai.
    """
    seen = {_artifact_key(a) for a in df.artifact}
    known = set(INVENTORY) | set(EXTRA_ARTIFACTS)
    missing = sorted(set(INVENTORY) - seen)
    unknown = sorted(seen - known)
    problems = []
    if missing:
        problems.append(f"hiện vật trong kiểm kê nhưng KHÔNG có collector: {missing}")
    if unknown:
        problems.append(f"có dòng nhưng không nằm trong kiểm kê: {unknown}")
    if problems:
        raise AssertionError("sổ cái không phủ hết kiểm kê — " + " | ".join(problems))


def coverage_summary(df: pd.DataFrame) -> tuple[int, int, list[str]]:
    """(số hiện vật đã có con số, tổng kiểm kê, danh sách chưa có).

    "Đã có con số" = có ít nhất một dòng khác `thieu`. Một hiện vật mà mọi
    dòng đều `thieu` thì chưa tái lập được, dù nó đã xuất hiện trong sổ cái.
    """
    done = {_artifact_key(a) for a in df[df.status != "thieu"].artifact}
    have = [k for k in INVENTORY if k in done]
    return len(have), len(INVENTORY), [k for k in INVENTORY if k not in done]


def collect() -> pd.DataFrame:
    rows: list[Row] = []
    rows += _fig1()
    rows += _fig2()
    for m in ("drebin", "deepdrebin"):
        rows += _fig3(m) + _fig5(m) + _table2(m) + _table1(m)
        rows += _table3_fig7(m) + _fig10_11(m)
    rows += _fig4() + _fig12() + _fig13() + _ember() + _exp10()
    rows += _table4() + _table4_rejection()
    df = pd.DataFrame([vars(r.finish()) for r in rows])[
        ["artifact", "model", "quantity", "ours", "paper", "delta",
         "status", "source", "command", "note"]]
    check_coverage(df)
    return df[
        ["artifact", "model", "quantity", "ours", "paper", "delta",
         "status", "source", "command", "note"]]


def to_markdown(df: pd.DataFrame) -> str:
    import platform
    from datetime import datetime

    counts = df.status.value_counts().to_dict()
    out = ["# Sổ cái kết quả tái lập — P2 (TESSERACT Extended)", "",
           f"Sinh lúc {datetime.now().isoformat(timespec='seconds')} · "
           f"Python {platform.python_version()} · numpy {np.__version__} · "
           f"pandas {pd.__version__}", "",
           "Mỗi dòng: con số của ta, con số bài báo công bố (nếu có), và "
           "**lệnh sinh ra nó**. `khong_so` nghĩa là bài báo không công bố "
           "giá trị tương ứng — không phải ta thất bại.", "",
           "| trạng thái | số dòng |", "|---|---|"]
    for k in ("khop", "lech", "khong_so", "thieu"):
        out.append(f"| {k} | {counts.get(k, 0)} |")
    out += ["", "## Chi tiết", "",
            "| hiện vật | mô hình | đại lượng | ta | bài báo | lệch | tt | nguồn | ghi chú |",
            "|---|---|---|---|---|---|---|---|---|"]
    for _, r in df.iterrows():
        f = lambda v: "" if v is None or (isinstance(v, float) and np.isnan(v)) else v
        out.append("| " + " | ".join(str(f(r[c])) for c in
                   ("artifact", "model", "quantity", "ours", "paper", "delta",
                    "status", "source", "note")) + " |")
    out += ["", "## Lệnh tái sinh", ""]
    for cmd in sorted(set(df.command) - {"— (không chạy được)"}):
        out.append(f"- `{cmd}`")
    return "\n".join(out) + "\n"
