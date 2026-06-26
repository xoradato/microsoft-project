# msproject-mpp

Generate a native Microsoft Project `.mpp` from an Excel workbook of tasks and
resources, driven by a small YAML config.

COM automation of MS Project is unreliable, so this tool takes a different path:
it builds [MSPDI XML](https://learn.microsoft.com/en-us/office-project/xml-data-interchange-xdi-schema)
with [MPXJ](https://www.mpxj.org/), which you then open in Project and Save As
`.mpp`. The Python engine is config-driven and stays stable across projects; only
the config changes.

It also ships as a [Claude](https://claude.com/claude-code) skill (`SKILL.md`), so
an agent can run the pipeline and walk the Project UI steps.

## What it builds

From the workbook and config, the engine produces tasks with a phase/milestone
outline, durations, fixed costs, custom fields, a custom base calendar, resources
(work / material / cost with rate tables), and predecessor links using Spanish
notation (`FC`/`CC`/`FF`/`CF` with `±Nd` lag). A few Project features stay manual
(budget-cost assignment, graphical indicators, grouping, PDF reports); see
[references/manual-steps.md](references/manual-steps.md).

## Prerequisites

- Python 3.10+
- A Java JDK 17+ (JDK 21 recommended). Auto-detected; set `JAVA_HOME` or
  `config.runtime.jvm_path` if needed.
- `pip install -r requirements.txt`

## Usage

```bash
# 1. copy the template and fill it for your project
cp config.example.yaml config.yaml

# 2. build the MSPDI XML
python build_mpp.py config.yaml

# 3. confirm counts and totals without opening Project
python verify.py config.yaml
```

Then open the generated `.xml` in MS Project (Import Wizard → "As a new project"),
apply any UI-only features, and Save As `.mpp`.

## Input workbook

Two sheets (names and columns are overridable in the config):

- **Tareas:** `id, name, dur, cost, preds`. A row whose name starts with `FASE`
  is a phase (summary); a non-phase row with duration 0 is a milestone.
- **Recursos:** `nombre, etiqueta, tipo, grupo, capmax, std, extra, uso, acumular,
  calendario`. `tipo` is `Trabajo` / `Material` / `Costo`.

## Example

```bash
python examples/sample_project/make_example_xlsx.py   # writes input.xlsx
python build_mpp.py  examples/sample_project/config.yaml
python verify.py     examples/sample_project/config.yaml
```

Compare the output against
[examples/sample_project/expected_verify.txt](examples/sample_project/expected_verify.txt).

## Configuration

See [config.example.yaml](config.example.yaml) for every field. Paths are resolved
relative to the config file. Keep machine-specific overrides in a gitignored
`config.local.yaml`.

## License

MIT. See [LICENSE](LICENSE).
