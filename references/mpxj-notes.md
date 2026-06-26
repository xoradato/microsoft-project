# MPXJ API notes (frozen)

These are the facts the engine relies on, so you never have to introspect MPXJ
again. Verified against mpxj 16.4 (the Python wrapper imports the Java classes
under the `org.mpxj` namespace; older 13.x used `net.sf.mpxj`).

## JVM startup

- Start the JVM once via `jvm_bootstrap.start()`. It resolves the JVM from, in
  order: an explicit path, `MSPROJECT_JVM_PATH`, `JAVA_HOME`, jpype's default, then
  a scan of standard install dirs (`C:\Program Files\Java\*`, Adoptium, Corretto,
  `/usr/lib/jvm/*`, macOS `JavaVirtualMachines`).
- The MPXJ jars ship inside the `mpxj` package (`<site-packages>/mpxj/lib/*.jar`).
- Import Java classes only **after** the JVM starts.

## Costs and money

- `Task.setFixedCost(JDouble)` takes currency units. MSPDI stores FixedCost in
  cents; MPXJ does that conversion for you, so pass plain currency.
- Resource rates use a `CostRateTable`. Build one `CostRateTableEntry` spanning
  `LocalDateTime.MIN`..`MAX` with a `Rate[]` of `[standard, overtime]` (HOURS), and
  attach with `res.setCostRateTable(0, crt)`.
- For Material resources, the standard rate is the per-unit cost; set the unit with
  `res.set(ResourceField.MATERIAL_LABEL, label)`.

## Calendar and durations

- Set `MinutesPerDay`, `MinutesPerWeek`, and `DaysPerMonth` on project properties
  **before** writing, so duration and lag day-conversion stay consistent. Use
  `jpype.JInt(...)` for these.
- Build the base calendar with `addDefaultBaseCalendar()`, set each weekday's
  `DayType` (WORKING/NON_WORKING) and clear/add `LocalTimeRange` work blocks, then
  `prj.setDefaultCalendar(cal)`.

## Predecessors (Spanish notation)

`FC` = FINISH_START, `CC` = START_START, `FF` = FINISH_FINISH, `CF` = START_FINISH.
Tokens look like `5FC+2d`, `2CC`, `13FC+2d`, `4`. Default type is FC. Lag is parsed
in days. Add with `Relation.Builder().predecessorTask(pred).type(rtype).lag(dur)`.

## Custom fields

`prj.getCustomFields().getOrCreate(TaskField.NUMBER1).setAlias("...")`, then
`task.set(TaskField.NUMBER1, JDouble(value))`.

## What MPXJ / MSPDI cannot do (UI-only)

Do these in the Project UI (see `manual-steps.md`):

- Assign a **budget cost amount** to the project summary task. MPXJ can flag a
  resource as budget (`setBudget(True)`) but cannot enter the budget value on the
  summary task. (VBA also fails here with error 1101.)
- **Graphical indicators** (the colored-alert columns) from a custom-field formula.
- **Grouping** views.
- **PDF report** export.

## Known-broken on the origin machine

COM automation (`MSProject.Application` via win32com) does not register as an
automation server; `winproj.exe` launches the full UI instead. Do not rely on COM.
