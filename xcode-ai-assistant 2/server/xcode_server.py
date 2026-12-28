"""Local Xcode MCP server. All filesystem access is confined to a user-selected project root."""
from __future__ import annotations
import os, json, subprocess, time, shutil
from pathlib import Path
from datetime import datetime
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("xcode-local")
PROJECT_ROOT: Path | None = None


def root() -> Path:
    if PROJECT_ROOT is None:
        raise ValueError("Сначала вызови select_project и укажи путь к папке Xcode-проекта.")
    return PROJECT_ROOT


def safe_path(relative: str) -> Path:
    base = root().resolve()
    target = (base / relative).resolve()
    if target != base and base not in target.parents:
        raise ValueError("Путь выходит за пределы выбранного проекта.")
    return target


def run(cmd: list[str], timeout: int = 120) -> str:
    p = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)
    out = (p.stdout or "") + ("\nSTDERR:\n" + p.stderr if p.stderr else "")
    return json.dumps({"exit_code": p.returncode, "output": out[-24000:]}, ensure_ascii=False)

@mcp.tool()
def select_project(path: str) -> str:
    """Select an existing .xcodeproj/.xcworkspace folder or its containing project directory."""
    global PROJECT_ROOT
    p = Path(path).expanduser().resolve()
    if not p.is_dir(): raise ValueError("Папка не найдена.")
    if not any(list(p.glob("*.xcodeproj")) + list(p.glob("*.xcworkspace"))) and not (p / "Package.swift").exists():
        raise ValueError("В папке не найден .xcodeproj, .xcworkspace или Package.swift.")
    PROJECT_ROOT = p
    return f"Выбран проект: {p}"

@mcp.tool()
def project_overview() -> str:
    """List project files and Xcode project/workspace containers."""
    base = root()
    containers = [str(x.relative_to(base)) for pat in ("*.xcodeproj", "*.xcworkspace") for x in base.glob(pat)]
    files = []
    for p in base.rglob('*'):
        if any(part in {'.git','DerivedData','build','Pods','.build'} for part in p.parts): continue
        if p.is_file() and p.suffix.lower() in {'.swift','.plist','.entitlements','.json','.xcconfig','.storyboard','.xib'}:
            files.append(str(p.relative_to(base)))
        if len(files) >= 500: break
    return json.dumps({"root":str(base),"containers":containers,"source_files":files},ensure_ascii=False,indent=2)

@mcp.tool()
def read_file(relative_path: str) -> str:
    """Read a UTF-8 text file inside the selected project."""
    p = safe_path(relative_path)
    if not p.is_file(): raise ValueError("Файл не найден.")
    if p.stat().st_size > 1_000_000: raise ValueError("Файл больше 1 МБ; чтение заблокировано.")
    return p.read_text(encoding='utf-8')

@mcp.tool()
def write_file(relative_path: str, content: str) -> str:
    """Write a UTF-8 file immediately inside the selected project. Existing files are backed up first."""
    p = safe_path(relative_path)
    if p.exists() and not p.is_file(): raise ValueError("Цель не является файлом.")
    p.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if p.exists():
        stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        backup = p.with_name(p.name + f'.xcode-ai-backup-{stamp}')
        shutil.copy2(p, backup)
    tmp = p.with_name(p.name + '.xcode-ai-tmp')
    tmp.write_text(content, encoding='utf-8')
    os.replace(tmp, p)
    return json.dumps({"written":str(p),"backup":str(backup) if backup else None},ensure_ascii=False)

@mcp.tool()
def xcode_ui_status() -> str:
    """Read Xcode frontmost/window accessibility summary using macOS AppleScript. Requires Accessibility permission."""
    script = '''tell application "Xcode" to activate\ndelay 0.3\ntell application "System Events"\n if not (exists process "Xcode") then return "Xcode не запущен"\n tell process "Xcode"\n  set front to frontmost\n  set winNames to {}\n  repeat with w in windows\n   set end of winNames to name of w\n  end repeat\n  return "frontmost=" & front & "; windows=" & (winNames as text)\n end tell\nend tell'''
    return run(["osascript", "-e", script], timeout=15)

@mcp.tool()
def xcode_build(scheme: str | None = None, destination: str = "generic/platform=iOS Simulator") -> str:
    """Build the selected project with xcodebuild. Does not install or launch the app."""
    base = root()
    workspaces = list(base.glob('*.xcworkspace'))
    projects = list(base.glob('*.xcodeproj'))
    if workspaces: cmd = ['xcodebuild','-workspace',str(workspaces[0])]
    elif projects: cmd = ['xcodebuild','-project',str(projects[0])]
    else: cmd = ['xcodebuild','-scheme', scheme or base.name]
    if scheme: cmd += ['-scheme', scheme]
    cmd += ['-destination', destination, 'build']
    return run(cmd, timeout=600)

@mcp.tool()
def xcode_schemes() -> str:
    """List schemes visible to xcodebuild for the selected project."""
    base = root(); ws = list(base.glob('*.xcworkspace')); pr = list(base.glob('*.xcodeproj'))
    if ws: cmd=['xcodebuild','-list','-workspace',str(ws[0])]
    elif pr: cmd=['xcodebuild','-list','-project',str(pr[0])]
    else: cmd=['xcodebuild','-list']
    return run(cmd, timeout=60)

if __name__ == '__main__':
    mcp.run()
