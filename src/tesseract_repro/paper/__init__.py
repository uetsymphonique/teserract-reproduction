"""Layer 0 — what the PAPER publishes. Pure data, no logic.

`reference` holds every number P2 prints; `grids` holds the sweep layout of
each figure. No module here may import anything else from `tesseract_repro`,
which is what lets every layer above use it without creating a cycle.
"""
