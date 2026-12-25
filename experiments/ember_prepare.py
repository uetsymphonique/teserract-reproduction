"""Index and vectorise EMBER for P2 §5.1 (Figures 8a and 9a).

This is data preparation, not an experiment: it turns 20 GB of raw JSONL into
one memory-mapped feature matrix under `cache/`, and writes the one table
that belongs in the record — how many samples of each class fall in each
month of 2017-2018.

Why not `ember.create_vectorized_features`
------------------------------------------
Elastic's helper vectorises all 2.1 million rows of both releases (~20 GB of
`.dat`), writes them INTO the dataset directory, and spawns one worker per
core. We need the 1.5 million labelled rows inside 2017-2018 and nothing
else, `data/` is extracted third-party content that stays read-only, and the
machine is shared.

The subsetting gap
------------------
P2 §5.1 reports "255,499 benign and 148,231 malicious" for 2017-2018 but
states no recipe for getting there. This script prints what the public data
actually holds, so the gap is a measured quantity rather than a complaint.
"""
from __future__ import annotations

import logging
import time

import pandas as pd

from tesseract_repro.core import cli, io
from tesseract_repro.ml.datasets import ember

log = logging.getLogger("ember_prepare")

#: What P2 §5.1 reports for the same two-year window.
PAPER_BENIGN, PAPER_MALWARE = 255_499, 148_231


def monthly_table(sel: pd.DataFrame) -> pd.DataFrame:
    """Benign / malware / total / malware-rate per calendar month."""
    t = pd.crosstab(sel["appeared"].dt.strftime("%Y-%m"), sel["label"])
    t = t.rename(columns={0: "benign", 1: "malware"})
    for col in ("benign", "malware"):
        if col not in t:
            t[col] = 0
    t = t[["benign", "malware"]]
    t["total"] = t["benign"] + t["malware"]
    t["mw_rate"] = (t["malware"] / t["total"]).round(6)
    return t.reset_index(names="month")


def main() -> None:
    ap = cli.standard_parser(__doc__, force=True)
    ap.add_argument("--name", default="p2-full",
                    help="name of the vectorised selection under cache/ember/")
    ap.add_argument("--workers", type=int, default=16,
                    help="worker processes (the machine is shared — keep it low)")
    ap.add_argument("--chunk", type=int, default=ember.CHUNK)
    ap.add_argument("--rebuild-index", action="store_true",
                    help="rescan the 20 GB of JSONL instead of using the cache")
    ap.add_argument("--keep-duplicates", action="store_true",
                    help="keep samples present in BOTH releases (default: drop)")
    ap.add_argument("--index-only", action="store_true")
    args = ap.parse_args()

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")

    t0 = time.time()
    index = ember.build_index(force=args.rebuild_index)
    log.info("index: %d rows in %.1f s", len(index), time.time() - t0)

    sel = ember.select(index, dedup=not args.keep_duplicates)
    nb = int((sel["label"] == 0).sum())
    nm = int((sel["label"] == 1).sum())
    log.info("selected %d rows: %d benign, %d malware (%.2f%% malware)",
             len(sel), nb, nm, 100 * nm / len(sel))
    log.info("P2 §5.1 reports %d benign, %d malware — we hold %.1fx the "
             "benign and %.1fx the malware, and no stated rule gets from "
             "one to the other",
             PAPER_BENIGN, PAPER_MALWARE, nb / PAPER_BENIGN, nm / PAPER_MALWARE)

    table = monthly_table(sel)
    io.write_csv(table, io.result_path("ember-selection.csv"), keys=["month"])
    log.info("wrote the monthly table: %d months", len(table))

    if args.index_only:
        return

    t1 = time.time()
    out = ember.vectorize_selection(sel, name=args.name, workers=args.workers,
                                    chunk=args.chunk, force=args.force)
    log.info("vectorised into %s in %.1f s", out, time.time() - t1)
    log.info("total %.1f s", time.time() - t0)


if __name__ == "__main__":
    main()
