from __future__ import annotations

import html
from pathlib import Path
from typing import Any


COLORS = {
    "A": "#2B59C3",
    "B": "#F18F01",
    "C": "#3B8B5E",
}


def write_gantt_svg(
    instance: dict[str, Any],
    evaluation: dict[str, Any],
    output_path: str | Path,
    *,
    title: str,
) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = evaluation["schedule_rows"]
    machine_ids = [machine["machine_id"] for machine in instance["machines"]]
    time_slots = instance["metadata"]["time_slots"]
    slot_width = 84
    row_height = 54
    left_margin = 120
    top_margin = 72
    width = left_margin + slot_width * time_slots + 40
    height = top_margin + row_height * len(machine_ids) + 80

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fbfaf6" />',
        f'<text x="{left_margin}" y="34" font-size="22" font-family="Helvetica, Arial, sans-serif" fill="#1d1d1f">{html.escape(title)}</text>',
        '<text x="120" y="56" font-size="12" font-family="Helvetica, Arial, sans-serif" fill="#555">색상은 product family, 점선은 시간 슬롯 경계</text>',
    ]

    for slot in range(time_slots + 1):
        x = left_margin + slot * slot_width
        parts.append(
            f'<line x1="{x}" y1="{top_margin - 18}" x2="{x}" y2="{height - 36}" stroke="#d8d2c4" stroke-dasharray="4,4" />'
        )
        if slot < time_slots:
            parts.append(
                f'<text x="{x + slot_width / 2}" y="{top_margin - 28}" text-anchor="middle" font-size="12" font-family="Helvetica, Arial, sans-serif" fill="#444">{slot}</text>'
            )

    machine_index = {machine_id: idx for idx, machine_id in enumerate(machine_ids)}
    for machine_id, index in machine_index.items():
        y = top_margin + index * row_height
        parts.append(
            f'<text x="36" y="{y + 25}" font-size="14" font-family="Helvetica, Arial, sans-serif" fill="#333">{html.escape(machine_id)}</text>'
        )
        parts.append(
            f'<line x1="{left_margin}" y1="{y + 36}" x2="{width - 24}" y2="{y + 36}" stroke="#e7dfcf" />'
        )

    for row in rows:
        machine_y = top_margin + machine_index[row["machine_id"]] * row_height
        x = left_margin + row["start"] * slot_width
        rect_width = row["duration"] * slot_width
        fill = COLORS.get(row["product_family"], "#7a7a7a")
        label = f'{row["job_id"]} ({row["start"]}-{row["finish"]})'
        parts.extend(
            [
                f'<rect x="{x + 4}" y="{machine_y}" rx="10" ry="10" width="{rect_width - 8}" height="28" fill="{fill}" opacity="0.92" />',
                f'<text x="{x + rect_width / 2}" y="{machine_y + 18}" text-anchor="middle" font-size="12" font-family="Helvetica, Arial, sans-serif" fill="#ffffff">{html.escape(label)}</text>',
            ]
        )
        if row["inspection_required"]:
            parts.append(
                f'<circle cx="{x + rect_width - 16}" cy="{machine_y + 14}" r="5" fill="#fff7e8" stroke="#7a4300" stroke-width="1.2" />'
            )

    parts.append("</svg>")
    output_path.write_text("\n".join(parts), encoding="utf-8")
