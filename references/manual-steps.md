# Manual steps in the Project UI (computer-use)

After `build_mpp.py` writes the XML and `verify.py` passes, finish in MS Project.
These steps need the UI; MPXJ cannot do them.

## 1. Import the XML

1. Open MS Project.
2. File → Open → pick the generated `output.xml`.
3. In the Import Wizard choose **As a new project**, then Finish.
4. Project schedules the auto-scheduled tasks. Check the start date and the
   calendar are what the config specified.

## 2. Budget cost on the project summary task

The engine created the budget resources; assign their amounts here.

1. Show the project summary task: Format tab → check **Project Summary Task**.
2. Select the summary task → **Resource** tab → **Assign Resources**.
3. Filter the list to budget resources and assign each one.
4. Switch to the **Task Usage** view, add the **Budget Cost** column, and enter each
   budget amount (from `budget_resources[].amount` in the config) on the summary
   task row.

## 3. Graphical indicators (alert columns)

1. Project tab → **Custom Fields**.
2. Pick the field (for example the one aliased to a budgeted-cost or status value).
3. Set the **Formula**, then **Graphical Indicators**, and define the colored
   icon rules from the exercise instructions.
4. Insert that field as a column in the table.

## 4. Grouping

View tab → **Group by** → choose or define the grouping the instructions ask for.

## 5. PDF report export

1. Report tab → pick the report (for example **Costs**).
2. File → Export → **Create PDF/XPS Document** → save.

## 6. Save the .mpp

File → Save As → set type to **Project (\*.mpp)** → save.
