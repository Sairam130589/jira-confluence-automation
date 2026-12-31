# JQL Constructor

Use `tools/JQL_constructor.py` when you need to combine multiple JQL
conditions into one query. It joins the supplied conditions with `AND` and
parenthesizes each condition so grouped expressions such as `OR` keep their
meaning.

Run it from the project root and pass each condition as a separate quoted
command-line argument:

```powershell
python tools\JQL_constructor.py "project = SAMPLE_PROJECT" "issuetype in (Story, Bug)" "status = Open OR status = 'In Progress'"
```

The script prints the combined query to standard output. It does not validate
JQL syntax, add board/project/type restrictions automatically, or execute the
query against Jira. Include the intended scope in the supplied conditions and
review the generated query before using it.
