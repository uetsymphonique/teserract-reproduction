"""Layer 1 — infrastructure: configuration, I/O, command line, presentation.

May import: `tesseract_repro.settings`, `tesseract_repro.paper` (pure data).
Must not import: `tesseract_repro.ml`, `tesseract_repro.report`. The rule is
enforced by `tests/test_layering.py`, not left to convention.
"""
