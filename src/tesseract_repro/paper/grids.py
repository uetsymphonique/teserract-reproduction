"""The sweep layout of each P2 figure/table — *what is swept*, not *how it is run*.

Kept apart from `tesseract_repro.settings` because the two change for
different reasons. `Settings` changes when we want to run differently (another
seed, fewer features, another path). The constants below change **only when
the paper changes** — they describe the experimental layout P2 published, read
off its figure captions and table cells.

They used to live in `config.py`, right under a comment claiming that file
"only holds what controls HOW a run happens". They violated that very boundary.
"""
from __future__ import annotations

__all__ = ["MW_RATES", "AL_RATES", "TABLE1_SETTINGS", "TABLE1_ROW_LABELS"]

# --- Spatial bias: the malware ratios swept (Figure 3, Figure 5) ---------
MW_RATES = (0.10, 0.25, 0.50, 0.75, 0.90)

# --- Figure 11 (§6.1): monthly relabelling budget under active learning --
# Read off the figure legend. 0% coincides with Figure 6; 100% with Figure 10.
AL_RATES = ("0%", "1%", "5%", "10%", "25%")

# --- Table 1: the time-window layout of each row -------------------------
# Read off the black/grey cells of the table (pdftotext drops colour, so the
# page had to be rendered as an image). The five cells are the years 2014-2018.
TABLE1_SETTINGS: dict[str, dict | None] = {
    "10fold": None,                       # 10-fold CV over the whole set
    "temporally_inconsistent": {
        "train_gw": [2016], "train_mw": [2016],
        "test_gw": [2014, 2015, 2017, 2018],
        "test_mw": [2014, 2015, 2017, 2018]},
    "inconsistent_gw_mw": {
        "train_gw": [2015], "train_mw": [2014],
        "test_gw": [2018],  "test_mw": [2016]},
    "temporally_consistent": {
        "train_gw": [2014], "train_mw": [2014],
        "test_gw": [2015, 2016, 2017, 2018],
        "test_mw": [2015, 2016, 2017, 2018]},
}

TABLE1_ROW_LABELS = {
    "10fold": "10-fold CV",
    "temporally_inconsistent": "Temporally inconsistent",
    "inconsistent_gw_mw": "Temporally inconsistent gw/mw windows",
    "temporally_consistent": "Temporally consistent (realistic)",
}
