# Sprint Velocity

Use `tools/sprint_velocity.py` when you need to calculate a sprint's completed
story-point velocity from Jira sprint JSON.

Run it from the project root and supply the sprint number:

```powershell
python tools\sprint_velocity.py 12
```

By default, the script reads `jira_sprint_sample.json`. To use another Jira
sprint JSON export, provide its path with `--data`:

```powershell
python tools\sprint_velocity.py 12 --data path\to\sprint.json
```

Velocity is the sum of valid, non-negative Story Points for Stories and Bugs
in the selected sprint whose Jira status category is `done`. Other issue
types, unfinished work, and issues without an estimate do not contribute. The
input must include the sprint name and ID, the configured `storyPointsField`,
and the issues list. If `pagination.total` indicates that more issues exist
than are included, the script rejects the incomplete data. Its sprint name
must identify the requested number (for example, `Sprint 12`).

The script reads local JSON only; it does not connect to Jira. It reports an
error if the requested sprint does not match the data or if the issue data is
incomplete or malformed.
