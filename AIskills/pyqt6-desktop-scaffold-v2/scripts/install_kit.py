#!/usr/bin/env python3
"""Copy the UI kit for a project tier into a package.

    python install_kit.py <package_dir> --tier S|M|L [--tests] [--force]

S: theme, icons, frameless                      (one window, no persistence)
M: S + widgets, dialogs, settings, workers      (several views, background jobs)
L: M + models, bridge, core/events.py           (live data, large tables, CPU-bound work)
"""

import argparse
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
TIERS = {
    "S": ["theme", "icons", "frameless"],
    "M": ["theme", "icons", "frameless", "widgets", "dialogs", "settings", "workers"],
    "L": ["theme", "icons", "frameless", "widgets", "dialogs", "settings", "workers", "models", "bridge"],
}


def copy(src: Path, dst: Path, force: bool) -> str:
    if dst.exists() and not force:
        return f"skip   {dst} (exists; use --force)"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    return f"write  {dst}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("package_dir")
    parser.add_argument("--tier", required=True, choices=sorted(TIERS))
    parser.add_argument("--tests", action="store_true", help="also copy tests/conftest.py and tests/test_kit.py")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    pkg = Path(args.package_dir).resolve()
    ui, core = pkg / "ui", pkg / "core"
    log = []
    init = ui / "__init__.py"
    if not init.exists():
        ui.mkdir(parents=True, exist_ok=True)
        init.write_text('"""Presentation layer."""\n')
        log.append(f"write  {init}")
    for name in TIERS[args.tier]:
        log.append(copy(ASSETS / "kit" / f"{name}.py", ui / f"{name}.py", args.force))
    if args.tier == "L":
        core_init = core / "__init__.py"
        if not core_init.exists():
            core.mkdir(parents=True, exist_ok=True)
            core_init.write_text('"""Pure logic. No Qt imports."""\n')
        log.append(copy(ASSETS / "core" / "events.py", core / "events.py", args.force))
    if args.tests:
        root = pkg.parent.parent if pkg.parent.name == "src" else pkg.parent  # src layout keeps tests at the root
        tests = root / "tests"
        log.append(copy(ASSETS / "tests" / "conftest.py", tests / "conftest.py", args.force))
        target = tests / "test_kit.py"
        if target.exists() and not args.force:
            log.append(f"skip   {target} (exists; use --force)")
        else:
            text = (ASSETS / "tests" / "test_kit.py").read_text()
            text = text.replace('UI = "kit"', f'UI = "{pkg.name}.ui"').replace('CORE = "core"', f'CORE = "{pkg.name}.core"')
            target.write_text(text)
            log.append(f"write  {target}")
    print("\n".join(log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
