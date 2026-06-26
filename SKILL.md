---
name: msproject-mpp
description: Use when you need to produce a native Microsoft Project .mpp file (MS Project, Project Professional) from an xlsx of tasks and resources, or when handed an xlsx with Tareas/Recursos sheets plus a pdf of instructions for a project plan. Builds MSPDI XML with MPXJ via a config-driven engine, then guides the Project UI steps to save the .mpp.
---

# msproject-mpp

Generate a native `.mpp` from an xlsx + a YAML config, without re-deriving the
toolchain each time. COM automation does not work for this; the path is
MPXJ → MSPDI XML → open in Project → Save As `.mpp`.

## When to use

- An xlsx with a `Tareas` sheet (id, name, dur, cost, preds) and a `Recursos`
  sheet, usually plus a pdf describing calendar, budget, and custom-field needs.
- The deliverable is a `.mpp`.

## Procedure

1. **Fill the config.** Read the xlsx and pdf. Copy `config.example.yaml` to a new
   `config.yaml` (keep it next to the xlsx). Set the project name, author, start
   date, source/output paths, calendar working hours, custom fields, and budget
   resources from the instructions.
2. **Build.** `python build_mpp.py config.yaml` writes the MSPDI XML.
3. **Verify.** `python verify.py config.yaml`. Confirm task count, leaf vs.
   summary, milestones, link count, resource/budget count, and total fixed cost
   match the source. If anything is off, fix `config.yaml` and rebuild.
4. **Open and finish in Project.** Follow `references/manual-steps.md`: import the
   XML, apply the UI-only features (graphical indicators, budget-cost assignment,
   grouping, PDF report), then Save As `.mpp`.
5. **Refresh.** When the source xlsx changes, re-run steps 2–3 on the same config.

## What the engine handles vs. the UI

The engine covers tasks, the phase/milestone outline, durations, fixed costs,
custom fields, the es-notation predecessors (`FC`/`CC`/`FF`/`CF` with `±Nd` lag), a
custom base calendar, and resources (Trabajo/Material/Costo with rate tables). It
creates budget resources but cannot assign their amounts to the summary task. See
`references/mpxj-notes.md` for the frozen API facts and the UI-only list.

## Self-update rule

When you hit a Project or MPXJ behavior these docs do not cover, append a dated
entry to `LESSONS.md`. If it changes the procedure, update the matching reference
file too.

## Example

`examples/sample_project/` has a runnable workbook, config, and expected verify
output. Build it with `python build_mpp.py examples/sample_project/config.yaml`.
