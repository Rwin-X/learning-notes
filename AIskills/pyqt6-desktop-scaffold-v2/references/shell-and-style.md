# Shell and style

## Verified QSS pitfalls (rendered offscreen and checked by pixel)

1. A universal `QWidget { background-color: X }` rule paints every `QLabel` inside a card with X. The kit uses `QMainWindow, QDialog` for the window and `QLabel { background: transparent }`.
2. A `QWidget` subclass does not paint QSS `background` or `border` unless `setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)`. Prefer `QFrame` for panels (`Card`, `windowFrame`).
3. Changing a dynamic property (`setProperty("maximized", True)`) needs `repolish(widget)` to re-evaluate selectors like `[maximized="true"]`.
4. A custom `paintEvent` bypasses QSS for that widget. The kit's painted widgets read colors from `theme` instead.
5. `QComboBox` and `QCheckBox` glyphs need images in QSS. `theme.ensure_assets()` generates two tiny PNGs at runtime into the temp folder; there are no binary assets in the repo.

## Customizing

- Accent or palette: edit constants in `theme.py`; the stylesheet and painted widgets follow.
- New styled role: add a rule keyed by `objectName` in `_QSS`, then `widget.setObjectName("role")`.
- Never add colors in view files. If a color is missing, add a constant.
- Native pickers (`QFileDialog`) follow the dark `QPalette`; their layout is the OS's. Mention this limit instead of fighting it.

## Frameless caveats

- `startSystemMove` and `startSystemResize` give native snapping and work on Wayland. If they return False (some platforms), the kit falls back to manual geometry.
- Dragging a maximized window is disabled; double-click the bar to restore.
- No OS shadow on frameless windows; the 1px border (`windowFrame`) separates it from the desktop. The border disappears when maximized.
- Unverified without a real desktop: Windows 11 snap-layout hover on the maximize button, macOS traffic lights (the kit does not draw them).

## Fonts and DPI

Font stacks name Inter and JetBrains Mono with system fallbacks. Qt 6 scales for HiDPI by default; icons render at the screen device pixel ratio. Check sizes on a real monitor before claiming HiDPI correctness.
