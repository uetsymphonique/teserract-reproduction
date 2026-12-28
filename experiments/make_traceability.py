#!/usr/bin/env python
"""Build the results traceability matrix: results/TRACEABILITY.csv and results/TRACEABILITY.md.

Re-reads whatever is already in results/ — it trains nothing and runs in a few
seconds. Re-run it any time to bring the traceability matrix up to date with experiments
that have just finished.

    python experiments/make_traceability.py
"""
from __future__ import annotations

import tesseract_repro
from tesseract_repro.core import cli, io
from tesseract_repro.report import traceability, provenance


def main() -> None:
    cli.standard_parser(__doc__).parse_args()   # so `--help` answers uniformly
    tesseract_repro.setup_logging()
    df = traceability.collect()

    csv = io.result_path("TRACEABILITY.csv")
    md = io.result_path("TRACEABILITY.md")
    df.to_csv(csv, index=False)
    md.write_text(traceability.to_markdown(df), encoding="utf-8")

    have, total, missing = traceability.coverage_summary(df)
    print(f"Artifact coverage: {have}/{total} of P2's artifacts have a number")
    if missing:
        print(f"  still absent: {', '.join(missing)}")
    print()

    counts = df.status.value_counts()
    print(f"{len(df)} traceability rows")
    for k in ("match", "mismatch", "no_number", "missing"):
        print(f"  {k:<10} {int(counts.get(k, 0)):>3}")

    bad = df[df.status == "mismatch"]
    if len(bad):
        print("\nMISMATCHED rows:")
        for _, r in bad.iterrows():
            print(f"  {r.artifact:<10} {r.model:<11} {r.quantity:<46} "
                  f"ours={r.ours}  paper={r.paper}")

    flipped = df[df.sign_flip.fillna(False).astype(bool)]
    if len(flipped):
        print("\nOPPOSITE SIGN (our number points the other way):")
        for _, r in flipped.iterrows():
            print(f"  {r.artifact:<10} {r.model:<11} {r.quantity:<46} "
                  f"ours={r.ours}  paper={r.paper}  [{r.status}]")

    miss = df[df.status == "missing"]
    if len(miss):
        print("\nStill absent:")
        for _, r in miss.iterrows():
            print(f"  {r.artifact:<10} {r.model:<11} {r.note}")

    # The traceability matrix says how our numbers compare with the paper's. This says
    # whether those numbers still belong to the code in the working tree —
    # the question `table1-drebin.csv` answered wrongly for three days.
    sv = provenance.survey()
    print()
    print(sv.summary())
    for label, names in (("from other code", sv.stale),
                         ("this code, edited tree", sv.uncommitted)):
        if names:
            print(f"  {label}: {', '.join(names[:6])}"
                  f"{' …' if len(names) > 6 else ''}")

    print(f"\n-> {csv}\n-> {md}")


if __name__ == "__main__":
    main()
