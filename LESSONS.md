# Lessons

Append a dated entry when you meet a Project or MPXJ behavior the docs don't cover.
If it changes the procedure, update the matching reference file too.

## 2026-06-25 — Initial build

- mpxj 16.4 imports under `org.mpxj` (13.x used `net.sf.mpxj`).
- jpype's `getDefaultJVMPath()` fails when `JAVA_HOME` is unset even with a JDK
  installed under `C:\Program Files\Java\jdk-21`; `jvm_bootstrap` now scans common
  install dirs as a fallback.
- Verified end to end on `examples/sample_project`: 13 tasks (3 phases, 10 leaf, 2
  milestones), 10 predecessor links, 7 resources (2 budget), 6,000 total fixed cost.
