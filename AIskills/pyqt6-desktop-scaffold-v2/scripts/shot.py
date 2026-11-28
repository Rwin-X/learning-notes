#!/usr/bin/env python3
"""Render a widget to a PNG under the offscreen platform so the result can be looked at.

    python shot.py package.ui.main_window:MainWindow out.png [--size 960x600] [--path DIR] [--theme package.ui.theme]

The factory is a class or zero-argument callable returning a QWidget. Fonts and native
chrome differ from a real desktop; use this to check layout, color and spacing only.
"""

import argparse
import importlib
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("target", help="module:factory")
    parser.add_argument("out")
    parser.add_argument("--size", default="960x600")
    parser.add_argument("--path", action="append", default=[], help="extra sys.path entry (repeatable)")
    parser.add_argument("--theme", help="module that exposes apply_theme(app)")
    args = parser.parse_args()

    sys.path[:0] = [os.getcwd(), *args.path]
    from PyQt6.QtWidgets import QApplication

    app = QApplication([])
    if args.theme:
        importlib.import_module(args.theme).apply_theme(app)
    module_name, _, factory_name = args.target.partition(":")
    widget = getattr(importlib.import_module(module_name), factory_name)()
    width, height = (int(v) for v in args.size.lower().split("x"))
    widget.resize(width, height)
    widget.show()
    for _ in range(5):
        app.processEvents()
    ok = widget.grab().save(args.out)
    print(f"{'saved' if ok else 'FAILED to save'} {args.out} ({width}x{height})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
