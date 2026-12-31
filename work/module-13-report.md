# Module 13 Completion Report

## MCP Configuration
```json
{
  "servers": {
    "echo-windows": {
      "type": "stdio",
      "command": "powershell",
      "args": ["-ExecutionPolicy", "Bypass", "-File", "./path/to/mcp-echo.ps1"]
    },
    "mcp.epam.com/jira": {
      "type": "http",
      "url": "https://mcp.epam.com/mcp/jira"
    }
  }
}
```

## Configured Servers
- echo-windows
- mcp.epam.com/jira

## MCP Tool Test
- Tool used: echo
- Output:
Module 13 MCP tool test
