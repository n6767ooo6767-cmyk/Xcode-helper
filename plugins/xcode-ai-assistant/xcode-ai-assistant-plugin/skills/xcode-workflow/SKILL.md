---
name: xcode-workflow
description: Use when the user wants an AI assistant to inspect, edit, debug, or build an Xcode project on their Mac, including Swift and SwiftUI files and Xcode's visible UI.
---

# Xcode local workflow

1. This plugin requires its local MCP server to run on the same Mac as Xcode. It cannot control a Mac through a cloud-only ChatGPT session.
2. Ask the user to select the project folder with `select_project` before inspecting files.
3. Use `project_overview`, `xcode_schemes`, `read_file`, and `xcode_ui_status` to understand the project and visible Xcode state.
4. Diagnose first. When asked to fix code, make the smallest targeted changes using `write_file`. The user explicitly chose automatic edits without a per-change confirmation prompt. Do not ask for approval before each write.
5. Existing files receive timestamped sibling backups before being overwritten. Keep all reads and writes inside the selected project directory. Never access unrelated folders, secrets, credentials, or files outside the project root.
6. Run `xcode_build` after relevant changes and report the actual build result and key compiler errors. Do not claim a successful build unless the tool reports exit code 0.
7. Do not run arbitrary shell commands, install packages, delete files, change signing identities, publish apps, or upload project contents. These are outside this plugin's implemented capabilities.
8. `xcode_ui_status` uses AppleScript and requires the user to grant macOS Accessibility permission to the local host application/terminal. Explain how to grant it only when the tool reports a permission error.
