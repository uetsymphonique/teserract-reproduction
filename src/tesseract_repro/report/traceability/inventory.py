"""P2's artifact inventory — a claim stated independently of the collecting code."""
from __future__ import annotations

__all__ = ["INVENTORY", "EXTRA_ARTIFACTS"]

# ======================================================================
#  The artifact inventory — and why it has to exist
#
#  P2's Table 4 was missed across several rounds of reporting. The cause was
#  not one moment of carelessness: `collect()` used to call a hand-written
#  list of functions, so an artifact with NO collector simply never appeared —
#  no error, no warning, not one traceability row. A silent omission.
#
#  INVENTORY is an independent claim: "P2 has exactly these 17 artifacts". It
#  is read off the paper's contents, not off the code. `collect()` compares
#  the two sides and **raises** if they differ. Adding an artifact to the
#  inventory and forgetting to write its collector makes the traceability matrix fail to
#  build — which is the behaviour we want.
#
#  This is a deliberately reduced version of the "each experiment declares its
#  own rows" design. The full design would have to change all 11 scripts and
#  would only move *where* the code lives; it would not fix the failure that
#  actually happened. That failure was that **nobody compared the paper's
#  artifact list against the collector list**, and the 40 lines below fix
#  exactly that.
# ======================================================================

#: 13 figures + 4 tables. The key is the `artifact` prefix the Rows use.
INVENTORY: dict[str, str] = {
    "Figure 1":  "dataset distribution over time (§2.3)",
    "Figure 2":  "time decay, 4 panels all-features / top-10k (§2.4)",
    "Figure 3":  "spatial bias — sweeping the TEST malware ratio (§3.1)",
    "Figure 4":  "motivating example, linear SVM on 2 features (§3)",
    "Figure 5":  "spatial bias — sweeping the TRAIN malware ratio (§3.1)",
    "Figure 6":  "time decay at delta = phi = 10% (§4.4)",
    "Figure 7":  "before/after Algorithm 1, 6 panels (§4.4)",
    "Figure 8":  "EMBER — time decay (§5.1)",
    "Figure 9":  "EMBER — cumulative estimate (§5.1)",
    "Figure 10": "incremental retraining (§6.1)",
    "Figure 11": "uncertainty-based active learning (§6.1)",
    "Figure 12": "rejection with TRANSCENDENT (§6.1)",
    "Figure 13": "the cumulative version of Figure 6 (Appendix A.3)",
    "Table 1":  "four bias scenarios x 8 columns (§3.2)",
    "Table 2":  "AUT by observation window tau (§4.2)",
    "Table 3":  "AUT after Algorithm 1 (§4.4)",
    "Table 4":  "performance-cost comparison of delay methods (§6.1)",
}

#: Artifacts of OUR OWN, absent from P2. Kept apart from INVENTORY so they are
#: never counted into the reproduction rate.
EXTRA_ARTIFACTS: dict[str, str] = {
    "Figure 14": "two timestamp axes — exp10, not in P2",
    "Probe: threads": "does the CPU thread count change the numbers — not in P2",
    "Probe: seeds": "seed variance with device and threads pinned — not in P2",
    "Probe: GPU determinism": "does enable_op_determinism() fix the GPU — not in P2",
    "Dataset: EMBER": ("what the public EMBER actually holds for 2017-2018, "
                       "against the counts P2 §5.1 states — prose, not a "
                       "numbered artifact, so it is not part of the 17"),
}
