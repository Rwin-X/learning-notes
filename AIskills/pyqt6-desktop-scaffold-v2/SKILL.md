---
name: pyqt6-desktop-scaffold-v2
description: Use this skill whenever building, extending, reviewing or restyling a PyQt6 desktop GUI (Qt Widgets) - password managers, media players, network or security dashboards, log viewers, utilities, any tool with a native window. Trigger on PyQt6, "desktop app", "GUI", "custom title bar", "frameless window", "dark UI", "add a window, dialog, table or widget to my Qt project", background threads in a Qt app, or Qt UI tests, even when the user names no conventions. Scales by project size (tier S small, M medium, L heavy) so small apps stay cheap in tokens. Ships a tested UI kit (theme, procedural icons, frameless shell, widgets, dialogs, workers, table models) installed by script. Version 2 of pyqt6-desktop-scaffold; if both are present, use this one. Not for web UIs, Electron, Tkinter, CLI-only tools, one-off scripts, or QML/Qt Quick (use the qt-development-skills for QML or C++).
---

# PyQt6 Desktop Scaffold v2

Minimal, dark, frameless desktop apps with a strict core/ui split. A tested kit supplies the shell, theme, icons, widgets, dialogs and background-task plumbing, so you install it instead of re-writing it.

Always: all code, comments, identifiers and UI strings in English. No emojis anywhere. When in doubt, remove a widget rather than add one.

## 1. Pick the tier first

| Tier | Fits | Install | Read |
|---|---|---|---|
| S | One window, one purpose, under ~600 lines of app code, at most one background job, no saved state | `--tier S` | Nothing. `references/kit-api.md` only for signatures you need |
| M | Several views or dialogs, saved settings, 2-3 kinds of background job, tables up to a few thousand rows | `--tier M` | `kit-api.md`; `threading.md` when you add a job; `shell-and-style.md` only when changing the look |
| L | Live streams, 10k+ rows, CPU-bound work, multiple windows, long pipelines, plugins, shipping to others | `--tier L` | `architecture.md` and `heavy-duty.md`, plus the M reads |

Choose the lower tier when unsure. The kit is additive: rerun the installer with a higher tier later; existing files are skipped unless `--force` is given (which overwrites your edits).

Token discipline: do not read kit sources or references outside your tier's list. `kit-api.md` has every signature. Run the scripts, do not read them.

## 2. Workflow

1. Write `core/` first: plain Python, no Qt imports, tested with plain pytest.
2. Install the kit: `python <skill>/scripts/install_kit.py <package_dir> --tier S|M|L --tests`
3. Subclass `FramelessWindow`, put content in `body_layout`. Render it and look at it:
   `python <skill>/scripts/shot.py <pkg>.ui.main_window:MainWindow shell.png --theme <pkg>.ui.theme --path src` (drop `--path src` for a flat layout), then view the PNG. Fix until it follows section 3.
4. Add views one at a time, using kit widgets before writing custom ones. Screenshot after each view.
5. The moment you write code that takes more than ~50 ms (disk, network, hashing, parsing), put it behind `run_task` (or `run_process`). Never "add threading later".
6. Add tests for `core/` and for each widget behavior you wrote; run `QT_QPA_PLATFORM=offscreen python -m pytest`.
7. Report honestly what ran and what could not be verified (real display, Windows/macOS/Wayland behavior, real fonts, HiDPI).

## 3. Rules and why

- **core/ never imports Qt.** Pure logic is testable without a display and reusable from a CLI. Qt adapters (workers, `QtBridge`) live in `ui/`. For event streams use `core/events.py` (`EventHub`) with `ui/bridge.py`.
- **UI thread paints only.** Jobs run through `run_task(fn, on_result=..., owner=self)`; callbacks arrive on the UI thread. Cancel with `handle.cancel()` and `ctx.check()` inside the job, never with a signal (a queued signal cannot run while the job blocks its thread). Pure-Python CPU work goes to `run_process`, because threads share the GIL. Call `workers.install(app)` once.
- **Honest progress.** Unknown duration means `ProgressLine.set_indeterminate()`, not a fabricated percentage.
- **Never connect a widget signal to a lambda that captures `self`.** It creates a reference cycle; the cyclic GC then frees the C++ widget at a random moment, even inside its own `paintEvent` (observed as a segfault). Use bound methods.
- **Look comes only from `ui/theme.py`.** No hex literals elsewhere. Never write a universal `QWidget { background-color }` rule: it paints every label opaque inside cards (verified). `QWidget` subclasses that need QSS backgrounds must set `WA_StyledBackground` (verified); prefer `QFrame` (`Card`).
- **Minimalism.** Near-black surfaces, one accent color. Hover is a subtle fill change. Selected is accent text plus a thin indicator, never a filled accent block. No shadows or gradients. Spacing in multiples of 4. Empty states instead of blank panels. A `Toast` instead of a modal for FYI messages; themed `Dialog`/`confirm` instead of `QMessageBox`.
- **Frameless via the kit.** `FramelessWindow` uses `startSystemMove` and `startSystemResize` (native snapping, Wayland-safe) with a manual fallback. Do not hand-roll `window.move()` dragging.
- **Icons are procedural** (`icons.py`, 32 names). No image assets; recolor by state.
- **Tables:** `QTableWidget` only for a few hundred static rows. Otherwise `build_table` (Model/View), and `BatchBuffer` for live feeds.
- **Security tools:** `PasswordField` for secrets, `copy_secret` for the clipboard, never log secrets.

## 4. Kit modules (copied to `<package>/ui/`)

| Module | Tier | Provides |
|---|---|---|
| `theme.py` | S | palette constants, QSS, dark `QPalette`, `apply_theme(app)` |
| `icons.py` | S | `IconButton`, `make_icon`, `icon_pixmap`, `paint_icon`, `ICON_NAMES` |
| `frameless.py` | S | `FramelessWindow`, `TitleBar`, resize grips |
| `widgets.py` | M | `Card`, `Toggle`, `ProgressLine`, `SidebarNav`, `SearchField`, `PasswordField`, `Toast`, `EmptyState`, `StatTile`, `SparkLine`, `ElidedLabel`, `copy_secret` |
| `dialogs.py` | M | `Dialog`, `confirm`, `info`, `prompt` |
| `settings.py` | M | `Settings` (typed INI), window geometry save/restore |
| `workers.py` | M | `run_task`, `run_process`, `BatchBuffer`, `shutdown`, `install` |
| `models.py` | L | `Column`, `RowTableModel`, `FilterSortProxy`, `build_table` |
| `bridge.py` + `core/events.py` | L | `QtBridge`, `EventHub` |

`assets/gallery.py` renders every widget: `python scripts/shot.py gallery:build_overview out.png --path assets`.

## 5. References (read only when your tier says so)

- `architecture.md`: layouts per tier, entry point, event hub, PySide6 port table
- `kit-api.md`: signatures of every kit class and function
- `shell-and-style.md`: QSS pitfalls, customizing the theme, frameless caveats
- `threading.md`: job patterns, cancel, shutdown, processes, anti-patterns
- `testing.md`: pytest-qt patterns, pixel assertions, screenshots
- `heavy-duty.md`: tier L performance, logging, crash handling, secrets, packaging

## 6. License and PySide6

PyQt6 is GPLv3 or commercial. If the project is distributed, it must comply with the GPL, which conflicts with a permissive default such as MIT in `github-project-scaffold`. Tell the user once at project start: license the project GPL-3.0, or use PySide6 (LGPL). This is a factual flag, not legal advice. The kit is written for PyQt6; `architecture.md` lists the PySide6 changes.

## 7. Verified environment

Written for Python 3.10+. The kit's 23 tests pass offscreen on Python 3.12 with PyQt6 6.12 and pytest-qt (also from a clean cache, after the GC fix above). Not verified here: real Windows, macOS or Wayland window behavior, HiDPI on real monitors, and the Inter and JetBrains Mono fonts (fallbacks are in the font stacks).
