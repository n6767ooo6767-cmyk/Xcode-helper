# Xcode AI Assistant (local MCP plugin)

This package provides a local MCP server for macOS. It can select and inspect one Xcode project, read/write source files (with automatic timestamped backups), query Xcode's visible window names, list schemes, and run `xcodebuild`.

## Requirements
- macOS with Xcode and Command Line Tools installed
- Python 3.10+
- A host that supports local stdio MCP servers (for example, a local coding-agent host)

## Install dependencies
```bash
python3 -m pip install -r requirements.txt
```

## MCP server command
```bash
python3 server/xcode_server.py
```

Configure the host to launch the command from this plugin directory. `mcp.json` uses `${PLUGIN_ROOT}` for that purpose.

## First use
1. Start the local MCP server through the host.
2. Call `select_project` with the full path to a folder containing `.xcodeproj` or `.xcworkspace`.
3. Call `project_overview` and `xcode_schemes`.
4. Use `xcode_ui_status` to inspect Xcode's front window; macOS may ask for Accessibility permission.

Edits are performed immediately, as requested, but existing files are backed up beside the original. All file operations are confined to the selected project folder.

## Important limitation
A cloud-hosted ChatGPT plugin cannot directly see or operate Xcode on a Mac. This package needs a local MCP-capable host on that same Mac. Saving the package as an account plugin does not itself install or run the local process in ChatGPT web/mobile.
