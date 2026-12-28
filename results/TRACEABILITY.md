# Reproduction traceability matrix — P2 (TESSERACT Extended)

Generated 2026-12-29T00:44:04 · Python 3.12.16 · numpy 2.0.2 · pandas 2.2.3

Each row: our number, the number the paper publishes (if any), and **the command that produced it**. `no_number` means the paper publishes no corresponding value — not that we failed.

| status | rows |
|---|---|
| match | 90 |
| mismatch | 40 |
| no_number | 65 |
| missing | 5 |

## Detail

| artifact | model | quantity | ours | paper | delta | status | source | note |
|---|---|---|---|---|---|---|---|---|
| Figure 1 | — | total samples | 259230 | 259230 | 0.0 | match | fig1-distribution.csv |  |
| Figure 1 | — | malware count | 26387 | 26387 | 0.0 | match | fig1-distribution.csv |  |
| Figure 1 | — | goodware count | 232843 | 232843 | 0.0 | match | fig1-distribution.csv |  |
| Figure 1 | — | mean monthly mw rate | 0.1002 | 0.1 | 0.0002 | match | fig1-distribution.csv |  |
| Figure 1 | — | months covered | 60 | 60 | 0.0 | match | fig1-distribution.csv |  |
| Figure 2a | drebin | AUT(F1,48m) all features | 0.4721 |  |  | no_number | exp01-drebin-full.json | the paper reports no separate AUT for this panel |
| Figure 2b | drebin | AUT(F1,48m) top-10k | 0.4962 | 0.5 | -0.0038 | match | exp01-drebin-top10000.json |  |
| Figure 2 | drebin | delta from top-10k selection | 0.0241 |  |  | no_number | — (derived) | FINDING 1: the caption does not say features were selected |
| Figure 2c | deepdrebin | AUT(F1,48m) all features | 0.4194 |  |  | no_number | exp01-deepdrebin-full.json | first layer 531,459,400 parameters; CPU 16 threads, 2h18 |
| Figure 2d | deepdrebin | AUT(F1,48m) top-10k | 0.4922 | 0.49 | 0.0022 | match | exp01-deepdrebin-top10000.json |  |
| Figure 2 | deepdrebin | delta from top-10k selection | 0.0728 |  |  | no_number | — (derived) | FINDING 1 (stronger for deepdrebin): 3x the drebin effect |
| Figure 3 | drebin | Precision(mw) rises with %mw test | yes | yes |  | match | fig3-drebin.csv |  |
| Figure 3 | drebin | F1(mw) inflates with %mw test | yes | yes |  | match | fig3-drebin.csv |  |
| Figure 3 | drebin | Precision(gw) falls with %mw test | yes | yes |  | match | fig3-drebin.csv |  |
| Figure 3 | drebin | Recall(mw) invariant while holding 20,690 mw (4 points) | yes | yes |  | match | fig3-drebin.csv |  |
| Figure 3 | deepdrebin | Precision(mw) rises with %mw test | yes | yes |  | match | fig3-deepdrebin.csv |  |
| Figure 3 | deepdrebin | F1(mw) inflates with %mw test | yes | yes |  | match | fig3-deepdrebin.csv |  |
| Figure 3 | deepdrebin | Precision(gw) falls with %mw test | yes | yes |  | match | fig3-deepdrebin.csv |  |
| Figure 3 | deepdrebin | Recall(mw) invariant while holding 20,690 mw (4 points) | yes | yes |  | match | fig3-deepdrebin.csv |  |
| Figure 4 | svm-2d | Recall(mw) rises with %mw train | yes | yes |  | match | fig4-motivating.csv |  |
| Figure 4 | svm-2d | Precision(mw) falls with %mw train | yes | yes |  | match | fig4-motivating.csv |  |
| Figure 5 | drebin | Recall(mw) rises with %mw train (test 10%) | yes | yes |  | match | fig5-drebin.csv |  |
| Figure 5 | drebin | Precision(mw) falls with %mw train (test 10%) | yes | yes |  | match | fig5-drebin.csv |  |
| Figure 5 | drebin | Recall(mw) rises with %mw train (test 90%) | yes | yes |  | match | fig5-drebin.csv |  |
| Figure 5 | drebin | Precision(mw) falls with %mw train (test 90%) | yes | yes |  | match | fig5-drebin.csv |  |
| Figure 5 | deepdrebin | Recall(mw) rises with %mw train (test 10%) | yes | yes |  | match | fig5-deepdrebin.csv |  |
| Figure 5 | deepdrebin | Precision(mw) falls with %mw train (test 10%) | yes | yes |  | match | fig5-deepdrebin.csv |  |
| Figure 5 | deepdrebin | Recall(mw) rises with %mw train (test 90%) | yes | yes |  | match | fig5-deepdrebin.csv |  |
| Figure 5 | deepdrebin | Precision(mw) falls with %mw train (test 90%) | yes | yes |  | match | fig5-deepdrebin.csv |  |
| Table 2 | drebin | cells matching (+/-0.02) | 31/31 | 31/31 |  | match | exp01-drebin-top10000.json |  |
| Figure 6 | drebin | AUT(F1,48m) | 0.4962 | 0.5 | -0.0038 | match | exp01-drebin-top10000.json |  |
| Table 2 | deepdrebin | cells matching (+/-0.02) | 15/31 | 31/31 |  | mismatch | exp01-deepdrebin-top10000.json |  |
| Figure 6 | deepdrebin | AUT(F1,48m) | 0.4922 | 0.49 | 0.0022 | match | exp01-deepdrebin-top10000.json |  |
| Table 3 | drebin | AUT(F1,48m) @ σ̂ | 0.4962 | 0.5 | -0.0038 | match | table3-drebin.csv |  |
| Table 3 | drebin | AUT(F1,48m) @ φ*_F1 | 0.523 | 0.51 | 0.013 | match | table3-drebin.csv |  |
| Table 3 | drebin | AUT(F1,48m) @ φ*_Pr | 0.4819 | 0.39 | 0.0919 | mismatch | table3-drebin.csv |  |
| Table 3 | drebin | AUT(F1,48m) @ φ*_Rec | 0.4212 | 0.37 | 0.0512 | mismatch | table3-drebin.csv |  |
| Table 3 | drebin | n_train @ φ*_F1 | 18990 |  |  | no_number | table3-drebin.csv | FINDING 7: P2's Table 3 has no n_train column |
| Figure 7a/d | drebin | delta AUT(F1,48m) after tuning | 0.0268 |  |  | no_number | exp05-drebin-tr2014-*.json | P2 claims all 6 panels improve |
| Figure 7b/e | drebin | delta AUT(F1,24m) after tuning | 0.0011 |  |  | no_number | exp05-drebin-tr2015-*.json | P2 claims all 6 panels improve |
| Figure 7c/f | drebin | delta AUT(F1,24m) after tuning | -0.0847 |  |  | no_number | exp05-drebin-tr2016-*.json | P2 claims all 6 panels improve |
| Table 3 | deepdrebin | AUT(F1,48m) @ σ̂ | 0.4922 | 0.49 | 0.0022 | match | table3-deepdrebin.csv |  |
| Table 3 | deepdrebin | AUT(F1,48m) @ φ*_F1 | 0.4275 | 0.53 | -0.1025 | mismatch | table3-deepdrebin.csv |  |
| Table 3 | deepdrebin | AUT(F1,48m) @ φ*_Pr | 0.4738 | 0.32 | 0.1538 | mismatch | table3-deepdrebin.csv |  |
| Table 3 | deepdrebin | AUT(F1,48m) @ φ*_Rec | 0.5547 | 0.3 | 0.2547 | mismatch | table3-deepdrebin.csv |  |
| Table 3 | deepdrebin | n_train @ φ*_F1 | 28485 |  |  | no_number | table3-deepdrebin.csv | FINDING 7: P2's Table 3 has no n_train column |
| Figure 7a/d | deepdrebin | delta AUT(F1,48m) after tuning | -0.0647 |  |  | no_number | exp05-deepdrebin-tr2014-*.json | P2 claims all 6 panels improve |
| Figure 7b/e | deepdrebin | delta AUT(F1,24m) after tuning | -0.0408 |  |  | no_number | exp05-deepdrebin-tr2015-*.json | P2 claims all 6 panels improve |
| Figure 7c/f | deepdrebin | delta AUT(F1,24m) after tuning | -0.0033 |  |  | no_number | exp05-deepdrebin-tr2016-*.json | P2 claims all 6 panels improve |
| Figure 8 | ember | AUT(F1,21m) — natural ratio | 0.9133 |  |  | no_number | fig08-ember-summary.csv | no C3 enforcement; test months sit at 33-66% malware, train at 49.1%. P2 publishes nothing for this arm |
| Figure 8 | ember | AUT(F1,21m) — C3 on test, phi untouched | 0.8832 |  |  | no_number | fig08-ember-summary.csv | Algorithm 1's true baseline: every test period at sigma-hat, training left at its own ratio |
| Figure 8 | ember | cost of enforcing C3 | 0.0301 |  |  | no_number | — (derived) | natural minus sigma — these two differ in the TEST ratio alone, so the gap is C3 and nothing else |
| Figure 8 | ember | AUT(F1,21m) | 0.8744 | 0.8 | 0.0744 | mismatch | fig08-ember-summary.csv | phi=0.25 and delta=sigma-hat=0.3672, both as stated in §5.1; only the sample membership differs |
| Figure 8 | ember | test periods | 21 | 21 | 0.0 | match | fig08-ember-summary.csv | 24 months of public data = 3 training + 21 test |
| Figure 8 | ember | our sigma-hat on the training block | 0.4913 | 0.25 | 0.2413 | mismatch | fig08-ember-summary.csv | P2 calls 0.25 'the original phi on the training data', so 0.25 IS its sigma-hat; ours is twice that, which is the subsetting gap showing up again |
| Figure 9 | ember | AUT(F1,21m) after Algorithm 1 | 0.8744 | 0.83 | 0.0444 | match | fig08-ember-summary.csv |  |
| Figure 9 | ember | phi* for F1 | 0.25 | 0.5 | -0.25 | mismatch | fig09-ember-grid.csv | grid step mu=0.05, as on the Android side. Algorithm 1 lands on the very ratio P2 started from |
| Figure 9 | ember | gain from Algorithm 1 | -0.0088 | 0.03 | -0.0388 | mismatch | — (derived) | the claim of §5.1 is the GAIN, not the level. Measured against `sigma`, never against `paper-rate`: the latter already has a tuning step applied |
| Figure 8 | hidost | AUT(F1,10w) |  |  |  | missing | — | HIDOST has no public download (checked 2026-12-17) |
| Figure 9 | hidost | AUT(F1,10w) after Algorithm 1 |  |  |  | missing | — | HIDOST has no public download (checked 2026-12-17) |
| Figure 10 | drebin | AUT(F1,48m) monthly retraining | 0.7939 | 0.79 | 0.0039 | match | exp07-drebin-incremental.json |  |
| Figure 11 | drebin | AUT(F1,48m) @ 0%/month | 0.4962 | 0.496 | 0.0002 | match | fig11-drebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | drebin | AUT(F1,48m) @ 1%/month | 0.6217 | 0.632 | -0.0103 | match | fig11-drebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | drebin | AUT(F1,48m) @ 5%/month | 0.6903 | 0.698 | -0.0077 | match | fig11-drebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | drebin | AUT(F1,48m) @ 10%/month | 0.7043 | 0.705 | -0.0007 | match | fig11-drebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | drebin | AUT(F1,48m) @ 25%/month | 0.7662 | 0.763 | 0.0032 | match | fig11-drebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 10 | deepdrebin | AUT(F1,48m) monthly retraining | 0.8323 | 0.82 | 0.0123 | match | exp07-deepdrebin-incremental.json |  |
| Figure 11 | deepdrebin | AUT(F1,48m) @ 0%/month | 0.4922 | 0.489 | 0.0032 | match | fig11-deepdrebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | deepdrebin | AUT(F1,48m) @ 1%/month | 0.6646 | 0.651 | 0.0136 | match | fig11-deepdrebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | deepdrebin | AUT(F1,48m) @ 5%/month | 0.7412 | 0.713 | 0.0282 | match | fig11-deepdrebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | deepdrebin | AUT(F1,48m) @ 10%/month | 0.7472 | 0.753 | -0.0058 | match | fig11-deepdrebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 11 | deepdrebin | AUT(F1,48m) @ 25%/month | 0.8296 | 0.793 | 0.0366 | match | fig11-deepdrebin.csv | paper value taken from Table 4 (the figure prints none) |
| Figure 12 | drebin | AUT(F1) on kept @ rejection 5% | 0.4987 |  |  | no_number | fig12-drebin-sweep.csv | P2 publishes no threshold; we use a quantile |
| Figure 12 | drebin | AUT(F1) on kept @ rejection 10% | 0.5329 |  |  | no_number | fig12-drebin-sweep.csv | P2 publishes no threshold; we use a quantile |
| Figure 12 | drebin | AUT(F1) on kept @ rejection 20% | 0.5502 |  |  | no_number | fig12-drebin-sweep.csv | P2 publishes no threshold; we use a quantile |
| Figure 12 | drebin | AUT(F1) on kept @ rejection 30% | 0.526 |  |  | no_number | fig12-drebin-sweep.csv | P2 publishes no threshold; we use a quantile |
| Figure 12 | deepdrebin | AUT(F1) on kept |  |  |  | missing | — | needs a SoftMax NCM; P2 states no formula |
| Figure 13 | drebin | AUT_cml(F1,48m) | 0.596 |  |  | no_number | fig13-cumulative.csv | point estimate 0.4962; FINDING 8: this function is commented out upstream |
| Figure 13 | deepdrebin | AUT_cml(F1,48m) | 0.5878 |  |  | no_number | fig13-cumulative.csv | point estimate 0.4922; FINDING 8: this function is commented out upstream |
| Table 1 | drebin | cells matching — 10fold | 4/4 | 4/4 |  | match | table1-drebin.csv |  |
| Table 1 | drebin | cells matching — inconsistent_gw_mw | 3/4 | 4/4 |  | mismatch | table1-drebin.csv |  |
| Table 1 | drebin | cells matching — temporally_consistent | 3/4 | 4/4 |  | mismatch | table1-drebin.csv |  |
| Table 1 | drebin | cells matching — temporally_inconsistent | 2/4 | 4/4 |  | mismatch | table1-drebin.csv |  |
| Table 1 | drebin | cells matching — TOTAL | 12/16 | 16/16 |  | mismatch | table1-drebin.csv | cell Ts90/Tr90 temporally_inconsistent: FINDING 3, most likely a typo in the paper |
| Table 1 | deepdrebin | cells matching — 10fold | 3/4 | 4/4 |  | mismatch | table1-deepdrebin.csv |  |
| Table 1 | deepdrebin | cells matching — inconsistent_gw_mw | 2/4 | 4/4 |  | mismatch | table1-deepdrebin.csv |  |
| Table 1 | deepdrebin | cells matching — temporally_consistent | 2/4 | 4/4 |  | mismatch | table1-deepdrebin.csv |  |
| Table 1 | deepdrebin | cells matching — temporally_inconsistent | 1/4 | 4/4 |  | mismatch | table1-deepdrebin.csv |  |
| Table 1 | deepdrebin | cells matching — TOTAL | 8/16 | 16/16 |  | mismatch | table1-deepdrebin.csv | cell Ts90/Tr90 temporally_inconsistent: FINDING 3, most likely a typo in the paper |
| Table 4 | drebin | No update — AUT(F1,48m) @ φ=σ̂ | 0.4962 | 0.496 | 0.0002 | match | exp01-drebin-top10000.json |  |
| Table 4 | drebin | No update — AUT(F1,24m) @ φ=σ̂ | 0.6087 | 0.609 | -0.0003 | match | exp01-drebin-top10000.json |  |
| Table 4 | deepdrebin | No update — AUT(F1,48m) @ φ=σ̂ | 0.4922 | 0.489 | 0.0032 | match | exp01-deepdrebin-top10000.json |  |
| Table 4 | deepdrebin | No update — AUT(F1,24m) @ φ=σ̂ | 0.6101 | 0.636 | -0.0259 | match | exp01-deepdrebin-top10000.json |  |
| Table 4 | drebin | No update — AUT(F1,48m) @ φ=φ*_F1 | 0.5033 | 0.505 | -0.0017 | match | exp11-drebin-phistar-noupdate.json |  |
| Table 4 | drebin | No update — AUT(F1,24m) @ φ=φ*_F1 | 0.6184 | 0.645 | -0.0266 | match | exp11-drebin-phistar-noupdate.json |  |
| Table 4 | deepdrebin | No update — AUT(F1,48m) @ φ=φ*_F1 | 0.4364 | 0.534 | -0.0976 | mismatch | exp11-deepdrebin-phistar-noupdate.json |  |
| Table 4 | deepdrebin | No update — AUT(F1,24m) @ φ=φ*_F1 | 0.5519 | 0.667 | -0.1151 | mismatch | exp11-deepdrebin-phistar-noupdate.json |  |
| Table 4 | drebin | AL: 1% — AUT(F1,48m) @ φ=σ̂ | 0.6217 | 0.632 | -0.0103 | match | exp07-drebin-al1.json |  |
| Table 4 | drebin | AL: 1% — AUT(F1,24m) @ φ=σ̂ | 0.7138 | 0.723 | -0.0092 | match | exp07-drebin-al1.json |  |
| Table 4 | deepdrebin | AL: 1% — AUT(F1,48m) @ φ=σ̂ | 0.6646 | 0.651 | 0.0136 | match | exp07-deepdrebin-al1.json |  |
| Table 4 | deepdrebin | AL: 1% — AUT(F1,24m) @ φ=σ̂ | 0.7345 | 0.66 | 0.0745 | mismatch | exp07-deepdrebin-al1.json |  |
| Table 4 | drebin | AL: 1% — AUT(F1,48m) @ φ=φ*_F1 | 0.6814 | 0.655 | 0.0264 | match | exp11-drebin-phistar-al1.json |  |
| Table 4 | drebin | AL: 1% — AUT(F1,24m) @ φ=φ*_F1 | 0.7646 | 0.74 | 0.0246 | match | exp11-drebin-phistar-al1.json |  |
| Table 4 | deepdrebin | AL: 1% — AUT(F1,48m) @ φ=φ*_F1 | 0.6656 | 0.657 | 0.0086 | match | exp11-deepdrebin-phistar-al1.json |  |
| Table 4 | deepdrebin | AL: 1% — AUT(F1,24m) @ φ=φ*_F1 | 0.74 | 0.686 | 0.054 | mismatch | exp11-deepdrebin-phistar-al1.json |  |
| Table 4 | drebin | AL: 1% — Lc(48m) labels | 1984 | 1993 | -9.0 | mismatch | exp07-drebin-al1.json | FINDING 11: the paper counts period 48's labels too, though no later period can use them |
| Table 4 | drebin | AL: 5% — AUT(F1,48m) @ φ=σ̂ | 0.6903 | 0.698 | -0.0077 | match | exp07-drebin-al5.json |  |
| Table 4 | drebin | AL: 5% — AUT(F1,24m) @ φ=σ̂ | 0.7769 | 0.778 | -0.0011 | match | exp07-drebin-al5.json |  |
| Table 4 | deepdrebin | AL: 5% — AUT(F1,48m) @ φ=σ̂ | 0.7412 | 0.713 | 0.0282 | match | exp07-deepdrebin-al5.json |  |
| Table 4 | deepdrebin | AL: 5% — AUT(F1,24m) @ φ=σ̂ | 0.8072 | 0.709 | 0.0982 | mismatch | exp07-deepdrebin-al5.json |  |
| Table 4 | drebin | AL: 5% — AUT(F1,48m) @ φ=φ*_F1 | 0.7185 | 0.722 | -0.0035 | match | exp11-drebin-phistar-al5.json |  |
| Table 4 | drebin | AL: 5% — AUT(F1,24m) @ φ=φ*_F1 | 0.8074 | 0.8 | 0.0074 | match | exp11-drebin-phistar-al5.json |  |
| Table 4 | deepdrebin | AL: 5% — AUT(F1,48m) @ φ=φ*_F1 | 0.7397 | 0.735 | 0.0047 | match | exp11-deepdrebin-phistar-al5.json |  |
| Table 4 | deepdrebin | AL: 5% — AUT(F1,24m) @ φ=φ*_F1 | 0.8059 | 0.735 | 0.0709 | mismatch | exp11-deepdrebin-phistar-al5.json |  |
| Table 4 | drebin | AL: 5% — Lc(48m) labels | 10007 | 10052 | -45.0 | mismatch | exp07-drebin-al5.json | FINDING 11: the paper counts period 48's labels too, though no later period can use them |
| Table 4 | drebin | AL: 10% — AUT(F1,48m) @ φ=σ̂ | 0.7043 | 0.705 | -0.0007 | match | exp07-drebin-al10.json |  |
| Table 4 | drebin | AL: 10% — AUT(F1,24m) @ φ=σ̂ | 0.808 | 0.808 | 0.0 | match | exp07-drebin-al10.json |  |
| Table 4 | deepdrebin | AL: 10% — AUT(F1,48m) @ φ=σ̂ | 0.7472 | 0.753 | -0.0058 | match | exp07-deepdrebin-al10.json |  |
| Table 4 | deepdrebin | AL: 10% — AUT(F1,24m) @ φ=σ̂ | 0.8143 | 0.757 | 0.0573 | mismatch | exp07-deepdrebin-al10.json |  |
| Table 4 | drebin | AL: 10% — AUT(F1,48m) @ φ=φ*_F1 | 0.7331 | 0.738 | -0.0049 | match | exp11-drebin-phistar-al10.json |  |
| Table 4 | drebin | AL: 10% — AUT(F1,24m) @ φ=φ*_F1 | 0.8169 | 0.815 | 0.0019 | match | exp11-drebin-phistar-al10.json |  |
| Table 4 | deepdrebin | AL: 10% — AUT(F1,48m) @ φ=φ*_F1 | 0.7499 | 0.764 | -0.0141 | match | exp11-deepdrebin-phistar-al10.json |  |
| Table 4 | deepdrebin | AL: 10% — AUT(F1,24m) @ φ=φ*_F1 | 0.8302 | 0.761 | 0.0692 | mismatch | exp11-deepdrebin-phistar-al10.json |  |
| Table 4 | drebin | AL: 10% — Lc(48m) labels | 20037 | 20127 | -90.0 | mismatch | exp07-drebin-al10.json | FINDING 11: the paper counts period 48's labels too, though no later period can use them |
| Table 4 | drebin | AL: 25% — AUT(F1,48m) @ φ=σ̂ | 0.7662 | 0.763 | 0.0032 | match | exp07-drebin-al25.json |  |
| Table 4 | drebin | AL: 25% — AUT(F1,24m) @ φ=σ̂ | 0.8081 | 0.809 | -0.0009 | match | exp07-drebin-al25.json |  |
| Table 4 | deepdrebin | AL: 25% — AUT(F1,48m) @ φ=σ̂ | 0.8296 | 0.793 | 0.0366 | match | exp07-deepdrebin-al25.json |  |
| Table 4 | deepdrebin | AL: 25% — AUT(F1,24m) @ φ=σ̂ | 0.8313 | 0.775 | 0.0563 | mismatch | exp07-deepdrebin-al25.json |  |
| Table 4 | drebin | AL: 25% — AUT(F1,48m) @ φ=φ*_F1 | 0.75 | 0.789 | -0.039 | match | exp11-drebin-phistar-al25.json |  |
| Table 4 | drebin | AL: 25% — AUT(F1,24m) @ φ=φ*_F1 | 0.8289 | 0.814 | 0.0149 | match | exp11-drebin-phistar-al25.json |  |
| Table 4 | deepdrebin | AL: 25% — AUT(F1,48m) @ φ=φ*_F1 | 0.838 | 0.801 | 0.037 | match | exp11-deepdrebin-phistar-al25.json |  |
| Table 4 | deepdrebin | AL: 25% — AUT(F1,24m) @ φ=φ*_F1 | 0.8338 | 0.791 | 0.0428 | match | exp11-deepdrebin-phistar-al25.json |  |
| Table 4 | drebin | AL: 25% — Lc(48m) labels | 50129 | 50355 | -226.0 | mismatch | exp07-drebin-al25.json | FINDING 11: the paper counts period 48's labels too, though no later period can use them |
| Table 4 | drebin | Inc. retrain — AUT(F1,48m) @ φ=σ̂ | 0.7939 | 0.794 | -0.0001 | match | exp07-drebin-incremental.json |  |
| Table 4 | drebin | Inc. retrain — AUT(F1,24m) @ φ=σ̂ | 0.8081 | 0.808 | 0.0001 | match | exp07-drebin-incremental.json |  |
| Table 4 | deepdrebin | Inc. retrain — AUT(F1,48m) @ φ=σ̂ | 0.8323 | 0.819 | 0.0133 | match | exp07-deepdrebin-incremental.json |  |
| Table 4 | deepdrebin | Inc. retrain — AUT(F1,24m) @ φ=σ̂ | 0.8288 | 0.812 | 0.0168 | match | exp07-deepdrebin-incremental.json |  |
| Table 4 | drebin | Inc. retrain — AUT(F1,48m) @ φ=φ*_F1 | 0.8155 | 0.802 | 0.0135 | match | exp11-drebin-phistar-incremental.json |  |
| Table 4 | drebin | Inc. retrain — AUT(F1,24m) @ φ=φ*_F1 | 0.8235 | 0.81 | 0.0135 | match | exp11-drebin-phistar-incremental.json |  |
| Table 4 | deepdrebin | Inc. retrain — AUT(F1,48m) @ φ=φ*_F1 | 0.838 | 0.838 | 0.0 | match | exp11-deepdrebin-phistar-incremental.json |  |
| Table 4 | deepdrebin | Inc. retrain — AUT(F1,24m) @ φ=φ*_F1 | 0.8392 | 0.834 | 0.0052 | match | exp11-deepdrebin-phistar-incremental.json |  |
| Table 4 | drebin | Inc. retrain — Lc(48m) labels | 200585 | 201490 | -905.0 | mismatch | exp07-drebin-incremental.json | FINDING 11: the paper counts period 48's labels too, though no later period can use them |
| Table 4 | drebin | Rejection (sigma) — no-rejection baseline AUT(F1,48m) | 0.4962 | 0.496 | 0.0002 | match | table4-rejection-drebin-sigma.csv | the reference point that says whether the Rejection row is comparable at all |
| Table 4 | drebin | Rejection (sigma) — AUT(F1,48m) @ Qc=29,391 | 0.575 | 0.537 | 0.038 | match | table4-rejection-drebin-sigma.csv | linearly interpolated over Qc |
| Table 4 | drebin | Rejection (sigma) — AUT(F1,24m) @ Qc=29,391 | 0.7571 | 0.658 | 0.0991 | mismatch | table4-rejection-drebin-sigma.csv | linearly interpolated over Qc |
| Table 4 | drebin | Rejection (phistar) — no-rejection baseline AUT(F1,48m) | 0.5033 | 0.505 | -0.0017 | match | table4-rejection-drebin-phistar.csv | the reference point that says whether the Rejection row is comparable at all |
| Table 4 | drebin | Rejection (phistar) — AUT(F1,48m) @ Qc=10,891 | 0.5319 | 0.558 | -0.0261 | match | table4-rejection-drebin-phistar.csv | linearly interpolated over Qc |
| Table 4 | drebin | Rejection (phistar) — AUT(F1,24m) @ Qc=10,891 | 0.6537 | 0.717 | -0.0633 | mismatch | table4-rejection-drebin-phistar.csv | linearly interpolated over Qc |
| Table 4 | drebin | delta AUT moving sigma-hat -> phi* on the Rejection row (Qc -63%) | -0.0431 | 0.021 | -0.0641 | mismatch | table4-rejection-drebin-{sigma,phistar}.csv | FINDING 13: the paper claims phi* quarantines two thirds less and is STILL better (+0.021); we measure it as WORSE |
| Table 4 | deepdrebin | Rejection (sigma) — AUT/Qc |  | 35127 |  | missing | — | needs a SoftMax NCM; P2 states no formula |
| Table 4 | deepdrebin | Rejection (phistar) — AUT/Qc |  | 19695 |  | missing | — | needs a SoftMax NCM; P2 states no formula |
| Figure 14 | drebin | AUT(F1,48m) — dex | 0.4962 |  |  | no_number | exp10-drebin-compare.csv | dex_date axis (P2's choice); train 57,740 samples, mw 9.9% |
| Figure 14 | drebin | AUT(F1,48m) — vts | 0.3429 |  |  | no_number | exp10-drebin-compare.csv | vt_scan_date axis (time of observation); train 38,979 samples, mw 9.8% |
| Figure 14 | drebin | AUT(F1,48m) — dexctl | 0.405 |  |  | no_number | exp10-drebin-compare.csv | dex_date axis, train downsampled to match vts; train 38,925 samples, mw 9.9% |
| Figure 14 | drebin | total delta AUT (dex -> vts) | -0.1533 |  |  | no_number | exp10-drebin-compare.csv | both axes SATISFY C1 |
| Figure 14 | drebin | delta AUT from train-set size | -0.0912 |  |  | no_number | exp10-drebin-compare.csv | 59.5% of the total gap |
| Figure 14 | drebin | delta AUT from the time axis ALONE | -0.0621 |  |  | no_number | exp10-drebin-compare.csv | 40.5% of the total gap; train size and mw rate controlled for. FINDING 10: C1 does not determine a unique split |
| Probe: threads | drebin | AUT(F1,48m) — 1 threads, run 1 | 0.495268 |  |  | no_number | probe-threads-drebin.csv | 24s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 1 threads, run 2 | 0.495268 |  |  | no_number | probe-threads-drebin.csv | 27s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 8 threads, run 1 | 0.495369 |  |  | no_number | probe-threads-drebin.csv | 22s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 8 threads, run 2 | 0.495369 |  |  | no_number | probe-threads-drebin.csv | 21s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 16 threads, run 1 | 0.495007 |  |  | no_number | probe-threads-drebin.csv | 27s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 16 threads, run 2 | 0.495007 |  |  | no_number | probe-threads-drebin.csv | 24s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 32 threads, run 1 | 0.495349 |  |  | no_number | probe-threads-drebin.csv | 21s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 32 threads, run 2 | 0.495349 |  |  | no_number | probe-threads-drebin.csv | 21s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 64 threads, run 1 | 0.496177 |  |  | no_number | probe-threads-drebin.csv | 21s on cpu |
| Probe: threads | drebin | AUT(F1,48m) — 64 threads, run 2 | 0.496177 |  |  | no_number | probe-threads-drebin.csv | 25s on cpu |
| Probe: threads | drebin | worst |run2-run1| at a FIXED thread count | 0.0 |  |  | no_number | probe-threads-drebin.csv | run-to-run noise — the control |
| Probe: threads | drebin | spread of AUT ACROSS thread counts | 0.00117 |  |  | no_number | probe-threads-drebin.csv | only meaningful against the row above |
| Probe: threads | deepdrebin | AUT(F1,48m) — 1 threads, run 1 | 0.469801 |  |  | no_number | probe-threads-deepdrebin.csv | 240s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 1 threads, run 2 | 0.469801 |  |  | no_number | probe-threads-deepdrebin.csv | 256s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 8 threads, run 1 | 0.466837 |  |  | no_number | probe-threads-deepdrebin.csv | 290s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 8 threads, run 2 | 0.466837 |  |  | no_number | probe-threads-deepdrebin.csv | 283s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 16 threads, run 1 | 0.470842 |  |  | no_number | probe-threads-deepdrebin.csv | 200s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 16 threads, run 2 | 0.470842 |  |  | no_number | probe-threads-deepdrebin.csv | 196s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 32 threads, run 1 | 0.458847 |  |  | no_number | probe-threads-deepdrebin.csv | 247s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 32 threads, run 2 | 0.458847 |  |  | no_number | probe-threads-deepdrebin.csv | 218s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 64 threads, run 1 | 0.466232 |  |  | no_number | probe-threads-deepdrebin.csv | 215s on cpu |
| Probe: threads | deepdrebin | AUT(F1,48m) — 64 threads, run 2 | 0.466232 |  |  | no_number | probe-threads-deepdrebin.csv | 246s on cpu |
| Probe: threads | deepdrebin | worst |run2-run1| at a FIXED thread count | 0.0 |  |  | no_number | probe-threads-deepdrebin.csv | run-to-run noise — the control |
| Probe: threads | deepdrebin | spread of AUT ACROSS thread counts | 0.011995 |  |  | no_number | probe-threads-deepdrebin.csv | only meaningful against the row above |
| Probe: seeds | deepdrebin | AUT(F1,48m) — seed 0 | 0.470842 |  |  | no_number | probe-seeds-deepdrebin.csv | 317s on cpu, 16 threads |
| Probe: seeds | deepdrebin | AUT(F1,48m) — seed 1 | 0.473864 |  |  | no_number | probe-seeds-deepdrebin.csv | 182s on cpu, 16 threads |
| Probe: seeds | deepdrebin | AUT(F1,48m) — seed 2 | 0.52473 |  |  | no_number | probe-seeds-deepdrebin.csv | 334s on cpu, 16 threads |
| Probe: seeds | deepdrebin | AUT(F1,48m) — seed 3 | 0.52411 |  |  | no_number | probe-seeds-deepdrebin.csv | 342s on cpu, 16 threads |
| Probe: seeds | deepdrebin | spread of AUT ACROSS seeds | 0.053888 |  |  | no_number | probe-seeds-deepdrebin.csv | seed variance alone, device and threads pinned |
| Probe: GPU determinism | deepdrebin | AUT(F1,48m) — determinism off, run 1 | 0.485403 |  |  | no_number | probe-gpudet-deepdrebin.csv | 292s on gpu, TF reports op_determinism=False |
| Probe: GPU determinism | deepdrebin | AUT(F1,48m) — determinism off, run 2 | 0.497632 |  |  | no_number | probe-gpudet-deepdrebin.csv | 152s on gpu, TF reports op_determinism=False |
| Probe: GPU determinism | deepdrebin | AUT(F1,48m) — determinism on, run 1 | 0.474533 |  |  | no_number | probe-gpudet-deepdrebin.csv | 340s on gpu, TF reports op_determinism=True |
| Probe: GPU determinism | deepdrebin | AUT(F1,48m) — determinism on, run 2 | 0.474533 |  |  | no_number | probe-gpudet-deepdrebin.csv | 332s on gpu, TF reports op_determinism=True |
| Probe: GPU determinism | deepdrebin | |run2-run1| with determinism off | 0.012229 |  |  | no_number | probe-gpudet-deepdrebin.csv | the control — must be > 0 to see anything |
| Probe: GPU determinism | deepdrebin | |run2-run1| with determinism on | 0.0 |  |  | no_number | probe-gpudet-deepdrebin.csv | the measurement |
| Probe: GPU determinism | deepdrebin | price of determinism (wall-clock ratio) | 1.513 |  |  | no_number | probe-gpudet-deepdrebin.csv | 336s with the switch vs 222s without |
| Dataset: EMBER | — | benign in 2017-2018 | 700000 | 255499 | 444501.0 | mismatch | ember-selection.csv | de-duplicated across the two releases: 25,652 sha256 are in both, all benign, labels and dates agreeing |
| Dataset: EMBER | — | malware in 2017-2018 | 800000 | 148231 | 651769.0 | mismatch | ember-selection.csv | de-duplicated across the two releases: 25,652 sha256 are in both, all benign, labels and dates agreeing |
| Dataset: EMBER | — | total | 1500000 | 403730 | 1096270.0 | mismatch | ember-selection.csv |  |
| Dataset: EMBER | — | overall malware rate | 0.5333 | 0.3672 | 0.1661 | mismatch | ember-selection.csv | P2's own ratio is below EVERY month of the public data but one, so malware was downsampled by some unstated rule |
| Dataset: EMBER | — | months covered | 24 | 24 | 0.0 | match | ember-selection.csv | 24 months = 3 training + 21 test, matching P2's AUT(F1,21m) |
| Figure 8 | ember | F1 (10-fold CV), 10 folds at sigma-hat | 0.9887 |  |  | no_number | fig08-ember-tenfold-sigma-mean.csv | std across folds 0.0004; P2 draws this line but prints no value for it |
| Figure 8 | ember | cost of ignoring time: 10-fold CV minus AUT(F1,21m) | 0.1144 |  |  | no_number | — (derived) | the whole argument of TESSERACT, in one number: what a paper with no C1 would report, minus what the same model and data deliver when tested forward in time |

## Commands to regenerate

- `experiments/ember_prepare.py`
- `experiments/fig01_dataset_overview.py`
- `experiments/fig03_05_spatial_bias.py --model deepdrebin`
- `experiments/fig03_05_spatial_bias.py --model drebin`
- `experiments/fig04_motivating.py`
- `experiments/fig06_decay_and_tau.py --model deepdrebin --top-k 10000`
- `experiments/fig06_decay_and_tau.py --model drebin --top-k 10000`
- `experiments/fig06_decay_and_tau.py --top-k {10000|none}`
- `experiments/fig07_algorithm1.py --model deepdrebin --part tune table3 fig7`
- `experiments/fig07_algorithm1.py --model drebin --part tune table3 fig7`
- `experiments/fig08_09_ember.py (via fig08_09_ember.sh)`
- `experiments/fig08_tenfold_ember.py (via fig08_tenfold_ember.sh --ratio sigma)`
- `experiments/fig10_11_delay.py (φ=σ̂)`
- `experiments/fig10_11_delay.py --model deepdrebin`
- `experiments/fig10_11_delay.py --model drebin`
- `experiments/fig12_rejection.py --model drebin`
- `experiments/fig13_cumulative.py`
- `experiments/probe_gpu_determinism.py --model deepdrebin --top-k 10000`
- `experiments/probe_seed_sensitivity.py --model deepdrebin --top-k 10000`
- `experiments/probe_thread_sensitivity.py --model deepdrebin --top-k 10000`
- `experiments/probe_thread_sensitivity.py --model drebin --top-k 10000`
- `experiments/probe_timestamp_axis.py --part probe runs`
- `experiments/tab01_bias_settings.py --model deepdrebin`
- `experiments/tab01_bias_settings.py --model drebin`
- `experiments/tab04_costs.py --model deepdrebin (φ=φ*_F1)`
- `experiments/tab04_costs.py --model drebin (φ=φ*_F1)`
- `experiments/tab04_costs.py --part rejection --model drebin`
