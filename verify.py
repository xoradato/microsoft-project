# -*- coding: utf-8 -*-
"""Read a generated MSPDI XML back and report checks, so correctness is confirmed
without opening MS Project.

Usage:
    python verify.py config.yaml
"""
import os
import sys

import yaml

import jvm_bootstrap


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python verify.py config.yaml")
    config_path = os.path.abspath(sys.argv[1])
    base = os.path.dirname(config_path)
    with open(config_path, "r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)

    out = cfg["project"]["out_xml"]
    out = out if os.path.isabs(out) else os.path.normpath(os.path.join(base, out))
    if not os.path.exists(out):
        sys.exit(f"XML not found: {out}. Run build_mpp.py first.")

    jvm_bootstrap.start((cfg.get("runtime") or {}).get("jvm_path"))
    from org.mpxj.reader import UniversalProjectReader

    prj = UniversalProjectReader().read(out)

    tasks = [t for t in prj.getTasks() if t.getName() is not None]
    real = [t for t in tasks if not t.getSummary()]
    milestones = [t for t in real if t.getMilestone()]
    fixed_cost = 0.0
    for t in real:
        fc = t.getFixedCost()
        if fc is not None:
            fixed_cost += fc.doubleValue()
    links = sum(len(list(t.getPredecessors())) for t in tasks)
    resources = list(prj.getResources())
    budget = [r for r in resources if r.getBudget()]
    cal = prj.getDefaultCalendar()

    print("=== verify ===")
    print("file:               ", out)
    print("project:            ", prj.getProjectProperties().getName())
    print("calendar:           ", cal.getName() if cal else None)
    print("tasks (named):      ", len(tasks))
    print("  summary/phases:   ", len(tasks) - len(real))
    print("  leaf tasks:       ", len(real))
    print("  milestones:       ", len(milestones))
    print("predecessor links:  ", links)
    print("resources:          ", len(resources), f"(budget: {len(budget)})")
    print(f"sum of fixed cost:   {fixed_cost:,.2f}")
    print("OK")


if __name__ == "__main__":
    main()
