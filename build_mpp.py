# -*- coding: utf-8 -*-
"""Build a Microsoft Project plan from an xlsx + a YAML config, and write MSPDI XML.

Open the resulting `.xml` in MS Project (Import Wizard, "As a new project") and
Save As `.mpp`. This engine stays stable across exercises; per-exercise variation
lives entirely in the config file.

Usage:
    python build_mpp.py config.yaml
"""
import os
import re
import sys

import openpyxl
import yaml

import jvm_bootstrap


def load_config(path):
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def resolve(base_dir, path):
    """Resolve a config path relative to the config file unless absolute."""
    if path is None:
        return None
    return path if os.path.isabs(path) else os.path.normpath(os.path.join(base_dir, path))


def clean(v):
    return None if v is None else str(v).strip()


def money(v):
    if v is None:
        return None
    s = str(v).replace("$", "").replace(",", "").strip()
    if s in ("", "-"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def read_tasks(ws, columns):
    idx = {name: i for i, name in enumerate(columns)}
    tasks = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[idx["id"]] is None:
            continue
        name = clean(r[idx["name"]])
        dur = r[idx["dur"]]
        cost = r[idx["cost"]]
        preds = clean(r[idx["preds"]]) if "preds" in idx else None
        is_phase = name.upper().startswith("FASE")
        is_milestone = (not is_phase) and (dur == 0)
        tasks.append(dict(
            id=int(r[idx["id"]]), name=name,
            dur=(int(dur) if dur is not None else None),
            cost=(float(cost) if cost is not None else None),
            preds=preds, is_phase=is_phase, is_milestone=is_milestone,
        ))
    return tasks


def read_resources(ws, columns):
    idx = {name: i for i, name in enumerate(columns)}

    def col(r, key):
        return r[idx[key]] if key in idx else None

    resources = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        nombre = clean(col(r, "nombre"))
        if not nombre:
            continue
        resources.append(dict(
            nombre=nombre, etiqueta=clean(col(r, "etiqueta")),
            tipo=clean(col(r, "tipo")), grupo=clean(col(r, "grupo")),
            std=money(col(r, "std")), extra=money(col(r, "extra")),
            uso=money(col(r, "uso")),
        ))
    return resources


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python build_mpp.py config.yaml")
    config_path = os.path.abspath(sys.argv[1])
    base = os.path.dirname(config_path)
    cfg = load_config(config_path)

    pcfg = cfg["project"]
    src = resolve(base, pcfg["src_xlsx"])
    out = resolve(base, pcfg["out_xml"])

    wb = openpyxl.load_workbook(src, data_only=True)
    xcfg = cfg.get("xlsx", {})
    tareas_sheet = xcfg.get("tareas_sheet", "Tareas")
    recursos_sheet = xcfg.get("recursos_sheet", "Recursos")
    tareas_cols = xcfg.get("tareas_columns", ["id", "name", "dur", "cost", "preds"])
    recursos_cols = xcfg.get("recursos_columns",
                             ["nombre", "etiqueta", "tipo", "grupo", "capmax",
                              "std", "extra", "uso", "acumular", "calendario"])

    tasks_data = read_tasks(wb[tareas_sheet], tareas_cols)
    resources_data = read_resources(wb[recursos_sheet], recursos_cols)
    print(f"Tasks read: {len(tasks_data)} | Resources read: {len(resources_data)}")
    total_cost = sum(t["cost"] for t in tasks_data if t["cost"])
    print(f"Sum of fixed costs: {total_cost:,.2f}")

    jvm_bootstrap.start((cfg.get("runtime") or {}).get("jvm_path"))
    build_project(cfg, base, tasks_data, resources_data, out)


def build_project(cfg, base, tasks_data, resources_data, out):
    import jpype
    from org.mpxj import (AccrueType, ConstraintType, CostRateTable,
                          CostRateTableEntry, DayType, Duration, Rate, Relation,
                          RelationType, ResourceField, ResourceType, TaskField,
                          TaskMode, TimeUnit)
    from org.mpxj import LocalTimeRange
    from org.mpxj.writer import FileFormat, UniversalProjectWriter
    from java.lang import Double as JDouble
    from java.time import DayOfWeek, LocalDateTime, LocalTime

    prj = __import__("org.mpxj", fromlist=["ProjectFile"]).ProjectFile()
    pc = prj.getProjectConfig()
    for setter in ("setAutoTaskUniqueID", "setAutoResourceUniqueID",
                   "setAutoCalendarUniqueID", "setAutoOutlineLevel",
                   "setAutoOutlineNumber", "setAutoWBS"):
        getattr(pc, setter)(True)

    pcfg = cfg["project"]
    props = prj.getProjectProperties()
    name = pcfg["name"]
    props.setName(name)
    props.setProjectTitle(name)
    if pcfg.get("author"):
        props.setAuthor(pcfg["author"])
    props.setDefaultDurationUnits(TimeUnit.DAYS)
    props.setNewTasksAreManual(False)

    sd = str(pcfg["start_date"])
    y, m, d = (int(x) for x in sd.split("-")[:3])
    props.setStartDate(LocalDateTime.of(y, m, d, 8, 0))

    ccfg = cfg["calendar"]
    props.setMinutesPerDay(jpype.JInt(ccfg["minutes_per_day"]))
    props.setMinutesPerWeek(jpype.JInt(ccfg["minutes_per_week"]))
    props.setDaysPerMonth(jpype.JInt(ccfg["days_per_month"]))

    cal = prj.addDefaultBaseCalendar()
    cal.setName(ccfg.get("name", "Custom calendar"))
    day_map = {
        "monday": DayOfWeek.MONDAY, "tuesday": DayOfWeek.TUESDAY,
        "wednesday": DayOfWeek.WEDNESDAY, "thursday": DayOfWeek.THURSDAY,
        "friday": DayOfWeek.FRIDAY, "saturday": DayOfWeek.SATURDAY,
        "sunday": DayOfWeek.SUNDAY,
    }
    working = ccfg.get("working_hours", {})
    for key, day in day_map.items():
        ranges = working.get(key, []) or []
        hrs = cal.getCalendarHours(day) or cal.addCalendarHours(day)
        hrs.clear()
        if ranges:
            cal.setCalendarDayType(day, DayType.WORKING)
            for start, end in ranges:
                sh, sm = (int(x) for x in start.split(":"))
                eh, em = (int(x) for x in end.split(":"))
                hrs.add(LocalTimeRange(LocalTime.of(sh, sm), LocalTime.of(eh, em)))
        else:
            cal.setCalendarDayType(day, DayType.NON_WORKING)
    prj.setDefaultCalendar(cal)

    # Resources
    def add_rate_table(res, std, extra):
        RateArr = jpype.JArray(Rate)
        rates = [Rate(std if std is not None else 0.0, TimeUnit.HOURS),
                 Rate(extra if extra is not None else 0.0, TimeUnit.HOURS)]
        entry = CostRateTableEntry(LocalDateTime.MIN, LocalDateTime.MAX,
                                   JDouble(0.0), RateArr(rates))
        crt = CostRateTable()
        crt.add(entry)
        res.setCostRateTable(0, crt)

    tipo_map = {"Trabajo": ResourceType.WORK, "Material": ResourceType.MATERIAL,
                "Costo": ResourceType.COST}
    for rd in resources_data:
        res = prj.addResource()
        res.setName(rd["nombre"])
        rtype = tipo_map.get(rd["tipo"], ResourceType.WORK)
        res.setType(rtype)
        if rd["grupo"]:
            res.setGroup(rd["grupo"])
        res.setAccrueAt(AccrueType.PRORATED)
        if rtype == ResourceType.WORK:
            add_rate_table(res, rd["std"], rd["extra"])
        elif rtype == ResourceType.MATERIAL:
            if rd["etiqueta"]:
                res.set(ResourceField.MATERIAL_LABEL, rd["etiqueta"])
            add_rate_table(res, rd["std"], None)

    # Budget resources: create them so they exist; amounts are assigned in the UI
    # (assigning budget cost to the project summary task is UI-only, see references).
    for br in cfg.get("budget_resources", []) or []:
        res = prj.addResource()
        res.setName(br["name"])
        res.setType(ResourceType.COST)
        res.setBudget(True)
        if br.get("group"):
            res.setGroup(br["group"])
        res.setAccrueAt(AccrueType.PRORATED)

    # Custom fields
    field_for = {}
    for cf in cfg.get("custom_fields", []) or []:
        field = getattr(TaskField, cf["field"])
        field_for[cf["field"]] = (field, cf.get("source"))
        try:
            prj.getCustomFields().getOrCreate(field).setAlias(cf.get("alias", cf["field"]))
        except Exception as e:  # noqa: BLE001
            print("custom field alias warning:", e)

    # Tasks (phase hierarchy)
    id_to_task = {}
    current_phase = None
    for td in tasks_data:
        if td["is_phase"]:
            t = prj.addTask()
            current_phase = t
        else:
            t = current_phase.addTask() if current_phase is not None else prj.addTask()
        t.setName(td["name"])
        t.setTaskMode(TaskMode.AUTO_SCHEDULED)
        if not td["is_phase"]:
            t.setConstraintType(ConstraintType.AS_SOON_AS_POSSIBLE)
            t.setDuration(Duration.getInstance(td["dur"] or 0, TimeUnit.DAYS))
            if td["is_milestone"]:
                t.setMilestone(True)
            if td["cost"] is not None:
                t.setFixedCost(JDouble(td["cost"]))
                t.setFixedCostAccrual(AccrueType.PRORATED)
                for field, source in field_for.values():
                    if source == "cost":
                        t.set(field, JDouble(td["cost"]))
        id_to_task[td["id"]] = t

    # Predecessors (es notation: FC=FS, CC=SS, FF=FF, CF=SF ; +Nd lag)
    type_es = {"FC": RelationType.FINISH_START, "CC": RelationType.START_START,
               "FF": RelationType.FINISH_FINISH, "CF": RelationType.START_FINISH}

    def parse_token(tok):
        m = re.match(r"^\s*(\d+)\s*(FC|CC|FF|CF)?\s*([+-]\d+)?\s*([dhwm])?\s*$", tok, re.I)
        if not m:
            raise ValueError(f"Could not parse predecessor: '{tok}'")
        pid = int(m.group(1))
        rtype = type_es.get((m.group(2) or "FC").upper(), RelationType.FINISH_START)
        lag = int(m.group(3)) if m.group(3) else 0
        return pid, rtype, lag

    links = 0
    for td in tasks_data:
        if not td["preds"]:
            continue
        succ = id_to_task[td["id"]]
        for tok in td["preds"].split(";"):
            tok = tok.strip()
            if not tok:
                continue
            pid, rtype, lag = parse_token(tok)
            b = (Relation.Builder().predecessorTask(id_to_task[pid]).type(rtype)
                 .lag(Duration.getInstance(lag, TimeUnit.DAYS)))
            succ.addPredecessor(b)
            links += 1
    print(f"Predecessor links created: {links}")

    UniversalProjectWriter(FileFormat.MSPDI).write(prj, out)
    print("WROTE:", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
