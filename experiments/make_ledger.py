#!/usr/bin/env python
"""Sinh sổ cái kết quả: results/LEDGER.csv và results/LEDGER.md.

Đọc lại mọi thứ đã có trong results/ — không huấn luyện gì, chạy trong vài
giây. Chạy lại bất cứ lúc nào để sổ cái bắt kịp các thực nghiệm mới xong.

    python experiments/make_ledger.py
"""
from __future__ import annotations

import tesseract_repro
from tesseract_repro.core import cli, io
from tesseract_repro.report import ledger


def main() -> None:
    cli.standard_parser(__doc__).parse_args()   # để `--help` trả lời đồng nhất
    tesseract_repro.setup_logging()
    df = ledger.collect()

    csv = io.result_path("LEDGER.csv")
    md = io.result_path("LEDGER.md")
    df.to_csv(csv, index=False)
    md.write_text(ledger.to_markdown(df), encoding="utf-8")

    have, total, missing = ledger.coverage_summary(df)
    print(f"Độ phủ hiện vật: {have}/{total} hiện vật của P2 đã có số")
    if missing:
        print(f"  chưa có: {', '.join(missing)}")
    print()

    counts = df.status.value_counts()
    print(f"{len(df)} dòng sổ cái")
    for k in ("khop", "lech", "khong_so", "thieu"):
        print(f"  {k:<10} {int(counts.get(k, 0)):>3}")

    bad = df[df.status == "lech"]
    if len(bad):
        print("\nCác dòng LỆCH:")
        for _, r in bad.iterrows():
            print(f"  {r.artifact:<10} {r.model:<11} {r.quantity:<46} "
                  f"ta={r.ours}  bài={r.paper}")

    miss = df[df.status == "thieu"]
    if len(miss):
        print("\nChưa có:")
        for _, r in miss.iterrows():
            print(f"  {r.artifact:<10} {r.model:<11} {r.note}")

    print(f"\n-> {csv}\n-> {md}")


if __name__ == "__main__":
    main()
