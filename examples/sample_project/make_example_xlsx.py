# -*- coding: utf-8 -*-
"""Generate input.xlsx for the sample project (neutral placeholder data).

Run once to (re)create the workbook:
    python make_example_xlsx.py
"""
import os

import openpyxl

HERE = os.path.dirname(__file__)

TAREAS = [
    # id, name, dur(days), fixed cost, predecessors (es notation)
    (1, "FASE 1: Discovery", None, None, None),
    (2, "Stakeholder interviews", 3, 600, None),
    (3, "Requirements document", 2, 300, "2"),
    (4, "Discovery sign-off", 0, None, "3"),          # milestone (dur 0)
    (5, "FASE 2: Build", None, None, None),
    (6, "Design mockups", 4, 800, "4"),
    (7, "Front-end development", 6, 1200, "6"),
    (8, "Back-end development", 6, 1500, "6CC"),       # start-start with 6
    (9, "Integration", 3, 500, "7;8"),
    (10, "FASE 3: Launch", None, None, None),
    (11, "QA testing", 4, 700, "9"),
    (12, "Deployment", 1, 400, "11FC+1d"),            # finish-start + 1 day lag
    (13, "Go live", 0, None, "12"),                   # milestone
]

RECURSOS = [
    # nombre, etiqueta, tipo, grupo, capmax, std, extra, uso, acumular, calendario
    ("Project manager", None, "Trabajo", "Team", 1, 40, 60, None, "Prorrateo", None),
    ("Developer", None, "Trabajo", "Team", 2, 35, 52, None, "Prorrateo", None),
    ("Designer", None, "Trabajo", "Team", 1, 30, 45, None, "Prorrateo", None),
    ("Cloud hosting", "month", "Material", "Infra", None, 25, None, None, "Prorrateo", None),
    ("Travel", None, "Costo", "Expenses", None, None, None, None, "Prorrateo", None),
]


def main():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tareas"
    ws.append(["id", "name", "dur", "cost", "preds"])
    for row in TAREAS:
        ws.append(list(row))

    wsr = wb.create_sheet("Recursos")
    wsr.append(["nombre", "etiqueta", "tipo", "grupo", "capmax",
                "std", "extra", "uso", "acumular", "calendario"])
    for row in RECURSOS:
        wsr.append(list(row))

    out = os.path.join(HERE, "input.xlsx")
    wb.save(out)
    print("Wrote", out)


if __name__ == "__main__":
    main()
