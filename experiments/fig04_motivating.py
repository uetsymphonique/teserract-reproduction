#!/usr/bin/env python
"""Figure 4 — the motivating example for spatial bias (P2 §3.1).

Original caption: "Motivating example for the intuition of spatial experimental
bias in training with Linear-SVM and two features, x1 and x2. The training
changes, but the testing points are fixed: 90% gw and 10% mw. When the
percentage of malware in the training increases, the decision boundary moves
towards the goodware class, improving Recall for malware but decreasing
Precision."

This is the only figure in the paper built on **synthetic data**, and it is
the most important one for understanding the rest: Figure 3, Figure 5 and
Table 1 are this same mechanism measured over 259,230 real applications. In
two dimensions you can see the hyperplane move; in ten thousand dimensions you
only see numbers.

The paper publishes no data-generation parameters, so the ABSOLUTE numbers
here cannot be compared with it. What can be compared — and what the figure is
entirely about — is the DIRECTION of the shift and the sign of the two trends.

    python experiments/fig04_motivating.py
"""
from __future__ import annotations
import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, plotting
from tesseract_repro.report import reporting
from tesseract_repro.settings import defaults

TRAIN_RATES = (0.10, 0.50, 0.90)       # the three scenarios of the caption
TEST_MW_RATE = 0.10                    # test fixed at 90% gw, 10% mw
N_TRAIN, N_TEST = 600, 2000


def make_blobs(n_gw: int, n_mw: int, rng) -> tuple[np.ndarray, np.ndarray]:
    """Two partly overlapping Gaussian blobs — the overlap is necessary; if
    they separated cleanly the hyperplane could sit anywhere and the figure
    would say nothing."""
    gw = rng.multivariate_normal([-1.1, -0.6], [[1.0, 0.25], [0.25, 0.8]], n_gw)
    mw = rng.multivariate_normal([1.1, 0.9], [[1.0, 0.2], [0.2, 0.9]], n_mw)
    X = np.vstack([gw, mw])
    y = np.r_[np.zeros(n_gw, int), np.ones(n_mw, int)]
    return X, y


def main() -> None:
    ap = cli.standard_parser(__doc__, seed=True)
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    from sklearn.metrics import precision_score, recall_score
    from sklearn.svm import LinearSVC

    rng = np.random.default_rng(args.seed)

    n_mw_te = int(N_TEST * TEST_MW_RATE)
    X_te, y_te = make_blobs(N_TEST - n_mw_te, n_mw_te, rng)

    fig, axes = plotting.panel(len(TRAIN_RATES), width=4.3, height=3.9,
                               sharex=True)
    rows = []
    pad = 0.5
    xlim = (X_te[:, 0].min() - pad, X_te[:, 0].max() + pad)
    ylim = (X_te[:, 1].min() - pad, X_te[:, 1].max() + pad)

    for ax, rate in zip(axes, TRAIN_RATES):
        n_mw = int(N_TRAIN * rate)
        X_tr, y_tr = make_blobs(N_TRAIN - n_mw, n_mw, rng)

        clf = LinearSVC(**{**defaults().drebin_params, "random_state": args.seed})
        clf.fit(X_tr, y_tr)
        y_pred = clf.predict(X_te)
        pr = float(precision_score(y_te, y_pred, zero_division=0))
        rc = float(recall_score(y_te, y_pred, zero_division=0))
        rows.append({"mw_rate_train": rate, "precision_mw": round(pr, 4),
                     "recall_mw": round(rc, 4),
                     "w1": float(clf.coef_[0][0]), "w2": float(clf.coef_[0][1]),
                     "b": float(clf.intercept_[0])})

        # test points (identical in all three panels) — gw pale, mw strong
        ax.scatter(*X_te[y_te == 0].T, s=7, c="#c9d9ef", edgecolors="none",
                   label="goodware (test)")
        ax.scatter(*X_te[y_te == 1].T, s=12, c="#f47230", edgecolors="none",
                   label="malware (test)")

        # the hyperplane w.x + b = 0, CLIPPED to the data frame: left free it
        # stretches the y-axis to +/-10 and squashes the points flat.
        w1, w2, b = clf.coef_[0][0], clf.coef_[0][1], clf.intercept_[0]
        xs = np.linspace(xlim[0], xlim[1], 200)
        ys = -(w1 * xs + b) / w2
        inside = (ys >= ylim[0]) & (ys <= ylim[1])
        ax.plot(xs[inside], ys[inside], color="#257de0", lw=2.2,
                label="decision boundary")
        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)

        ax.set_title(f"{rate:.0%} malware in train\n"
                     f"Precision {pr:.2f} · Recall {rc:.2f}", fontsize=9.5)
        ax.set_xlabel("$x_1$")

    axes[0].set_ylabel("$x_2$")
    out = plotting.finish(
        fig, "fig4-motivating", legend_from=axes[0], legend_cols=3,
        legend_y=-0.1, title_y=1.04,
        title="Figure 4 — the test set is fixed (90% gw / 10% mw); only the "
              "training composition changes")

    df = pd.DataFrame(rows)
    reporting.emit(df, "fig4-motivating", keys=["mw_rate_train"])
    print(f"-> {out}")

    print("\n=== Checking the mechanism P2 describes ===")
    a, z = rows[0], rows[-1]
    print(f"  %mw train {TRAIN_RATES[0]:.0%} -> {TRAIN_RATES[-1]:.0%}")
    print(f"    Recall(mw)    {a['recall_mw']:.3f} -> {z['recall_mw']:.3f}   "
          f"{'RISES ✔' if z['recall_mw'] > a['recall_mw'] else 'NO ✘'}")
    print(f"    Precision(mw) {a['precision_mw']:.3f} -> {z['precision_mw']:.3f}   "
          f"{'FALLS ✔' if z['precision_mw'] < a['precision_mw'] else 'NO ✘'}")
    # the boundary moving towards goodware <=> the signed distance to the gw
    # centre shrinking
    gw_centre = np.array([-1.1, -0.6])
    d = [(r["w1"] * gw_centre[0] + r["w2"] * gw_centre[1] + r["b"]) /
         np.hypot(r["w1"], r["w2"]) for r in rows]
    print("    signed distance from boundary to the goodware centre: "
          + " -> ".join(f"{v:.3f}" for v in d))
    print(f"    boundary moves TOWARDS goodware? "
          f"{'✔' if abs(d[-1]) < abs(d[0]) else '✘'}")


if __name__ == "__main__":
    main()
