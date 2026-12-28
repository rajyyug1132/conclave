"""A line chart as an SVG file, so that the report needs no chart library."""

from pathlib import Path

import pandas as pd

COLORS = {
    "Version 3": "#0f8a5f",
    "Version 2": "#0f8a5f",
    "Buy and hold": "#b07d1a",
    "Version 1": "#6c86a8",
    "Rules of version 2": "#6c86a8",
}
WIDTH, PANEL, LEFT, TOP = 860, 210, 52, 34


def _points(equity: pd.Series, low: float, high: float, top: float) -> str:
    step = (WIDTH - LEFT - 10) / (len(equity) - 1)
    height = PANEL - 50
    pairs = (
        f"{LEFT + i * step:.1f},{top + (high - value) / (high - low) * height:.1f}"
        for i, value in enumerate(equity)
    )
    return " ".join(pairs)


def _text(x: float, y: float, words: str, extra: str = "") -> str:
    return f'<text x="{x:.0f}" y="{y:.0f}" {extra}>{words}</text>'


def _panel(title: str, lines: dict[str, pd.Series], top: float) -> list[str]:
    weekly = {name: equity.iloc[::5] for name, equity in lines.items()}
    low = min(equity.min() for equity in weekly.values())
    high = max(equity.max() for equity in weekly.values())
    parts = [_text(LEFT, top - 10, title, 'font-weight="600"')]
    for value in (low, 1.0, high):
        y = top + (high - value) / (high - low) * (PANEL - 50)
        parts.append(
            f'<line x1="{LEFT}" x2="{WIDTH - 10}" y1="{y:.1f}" y2="{y:.1f}" stroke="#ddd"/>'
        )
        if value in (1.0, high):
            parts.append(_text(4, y + 4, f"${value:.2f}"))
    for name, equity in weekly.items():
        points = _points(equity, low, high, top)
        parts.append(
            f'<polyline points="{points}" fill="none" stroke="{COLORS[name]}" stroke-width="2"/>'
        )
    days = next(iter(weekly.values())).index
    for i in range(len(days)):
        if i == 0 or days[i].year != days[i - 1].year:
            x = LEFT + i * (WIDTH - LEFT - 10) / (len(days) - 1)
            parts.append(_text(x, top + PANEL - 34, str(days[i].year)))
    return parts


def growth(file: Path, panels: dict[str, dict[str, pd.Series]]) -> None:
    """One panel for each group: the value of one dollar."""
    parts = []
    for i, name in enumerate(next(iter(panels.values()))):
        x = LEFT + i * 170
        parts.append(f'<rect x="{x}" y="12" width="14" height="4" fill="{COLORS[name]}"/>')
        parts.append(_text(x + 20, 19, name))
    for i, (title, lines) in enumerate(panels.items()):
        parts += _panel(title, lines, TOP + 24 + i * PANEL)
    height = TOP + len(panels) * PANEL
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
        'font-family="Arial, sans-serif" font-size="13" fill="#333">'
        f'<rect width="{WIDTH}" height="{height}" fill="#fff"/>'
    )
    file.parent.mkdir(exist_ok=True)
    file.write_text(head + "\n".join(parts) + "</svg>\n")
