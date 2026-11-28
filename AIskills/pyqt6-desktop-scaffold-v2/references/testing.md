# Testing

Install tests with `install_kit.py ... --tests` (copies `tests/conftest.py` and `tests/test_kit.py`; tests for modules your tier lacks are skipped). Run:
`QT_QPA_PLATFORM=offscreen python -m pytest -q` (needs `pytest-qt`).

## Patterns

```python
def test_job_result(qtbot):
    got = []
    run_task(lambda ctx: 21 * 2, on_result=got.append, on_done=lambda: got.append("done"))
    qtbot.waitUntil(lambda: "done" in got, timeout=3000)
    assert got[0] == 42

def test_click(qtbot):
    toggle = Toggle(); qtbot.addWidget(toggle); toggle.show()
    qtbot.mouseClick(toggle, Qt.MouseButton.LeftButton)
    assert toggle.isChecked()
```
- Show windows with `qtbot.waitExposed(win)` before grabbing.
- Modal dialogs: schedule a `QTimer.singleShot(100, ...)` that clicks a button of `QApplication.activeModalWidget()`, then call `exec()`.
- Wait with `qtbot.waitUntil`; never fixed sleeps.

## Pixel assertions (catch styling regressions)

Grab the top-level window and map the child position; a lone `child.grab()` drops the parent background:
```python
point = widget.mapTo(window, QPoint(x, y))
assert QColor(window.grab().toImage().pixel(point)).name() == theme.BG_ELEVATED
```

## Screenshots for review

`python <skill>/scripts/shot.py pkg.ui.main_window:MainWindow out.png --theme pkg.ui.theme --path src [--size 1100x700]`, then view the PNG. Offscreen text uses whatever fonts exist, so judge layout, spacing and color, not typography.

## What to claim

Say what ran: unit tests, offscreen screenshots. State what did not: real display, native window behavior, other operating systems.
