"""The boundary between code that RUNS and code kept for REFERENCE.

The project holds three kinds of code, and mixing them is how a repository
becomes unreadable:

    src/tesseract_repro/   our code
    src/vendor/            borrowed code that DOES run     — on the import path
    vendor-reference/      borrowed code that does NOT run — off the import path

The third kind used to sit with the second. The consequence: `import
transcend` worked, even though not one line of the project calls it. A
package that never executes yet is ready to import is a trap — nothing stops
the next person from reaching for it instead of `tesseract.transcendent`.

This test holds that boundary. If a reference package is ever genuinely
needed, the right move is to **move it into `src/vendor/`** and fix the test,
not to punch a hole in the boundary.
"""
from __future__ import annotations

import ast
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
REFERENCE_ONLY = {p.name for p in (ROOT / "vendor-reference").iterdir()
                  if p.is_dir() and not p.name.startswith((".", "_"))}


def _top_level_imports(path: pathlib.Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out.add(node.module.split(".")[0])
        elif isinstance(node, ast.Import):
            out.update(a.name.split(".")[0] for a in node.names)
    return out


def test_there_is_something_to_guard():
    """With an empty reference directory the tests below pass meaninglessly."""
    assert REFERENCE_ONLY, "vendor-reference/ is empty — this test guards nothing"


def test_running_code_never_imports_a_reference_only_package():
    offenders = []
    for folder in ("src/tesseract_repro", "src/vendor", "experiments", "tests"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            if path.name == pathlib.Path(__file__).name:
                continue
            hit = _top_level_imports(path) & REFERENCE_ONLY
            if hit:
                offenders.append(f"{path.relative_to(ROOT)} -> {sorted(hit)}")
    assert not offenders, (
        "running code imports a reference-only package:\n  " + "\n  ".join(offenders)
        + f"\nReference packages: {sorted(REFERENCE_ONLY)}. To use one for real, "
        "move it to src/vendor/ and fix this test — do not loosen the boundary.")


def test_reference_only_packages_are_not_importable():
    """The boundary must exist at run time, not only on paper."""
    import importlib.util
    for name in sorted(REFERENCE_ONLY):
        assert importlib.util.find_spec(name) is None, (
            f"`{name}` is still importable — it is on sys.path. "
            "Check `where` in pyproject.toml.")


def test_every_reference_package_says_why_it_is_kept():
    """Dead code kept without a stated reason is code nobody dares delete later."""
    doc = (ROOT / "vendor-reference" / "README.md").read_text(encoding="utf-8")
    for name in sorted(REFERENCE_ONLY):
        assert f"`{name}/`" in doc or f"## {name}" in doc, (
            f"vendor-reference/README.md does not explain why `{name}` is kept")


def test_vendored_packages_resolve_to_the_files_in_this_repo():
    """Borrowed code must resolve to `src/vendor/`, not to some other
    directory with the same name.

    The trap is real on this machine: the project's parent directory is named
    `tesseract/`, the same as the package. Run Python from the grandparent
    directory and `import tesseract` binds to that empty *namespace package*
    instead of the real one. Submodules still resolve correctly today thanks
    to the editable install's finder, but that is thin cover — someone only
    has to drop a `metrics.py` into that other directory and the numbers
    change with no warning.

    So we check what actually matters: the **file** that gets loaded, not the
    name.
    """
    import importlib

    vendor = ROOT / "src" / "vendor"
    for pkg, sub in (("tesseract", "metrics"), ("ember", None)):
        mod = importlib.import_module(f"{pkg}.{sub}" if sub else pkg)
        got = pathlib.Path(mod.__file__).resolve()
        assert got.is_relative_to(vendor), (
            f"{pkg}{'.' + sub if sub else ''} loaded from {got}, "
            f"not from {vendor}. A same-named directory is shadowing the package.")
