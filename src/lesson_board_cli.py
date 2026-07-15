from __future__ import annotations

import argparse
import json
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.k12_kgraph_query import ALL_SUBJECTS

BRIDGE_SCRIPT = ROOT / "src" / "lesson_bridge_server.py"
BUILD_SCRIPT = ROOT / "src" / "build_lesson_board.py"
INGEST_SCRIPT = ROOT / "src" / "ingest_learning_feedback.py"
PLANNER_SCRIPT = ROOT / "src" / "k12_planner.py"
DEFAULT_PORT = 8124


def run_python(script: Path, *args, **kwargs):
    cmd = [sys.executable, str(script), *args]
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, cwd=ROOT, **kwargs)


def cmd_start_bridge(args):
    """Start the local bridge server."""
    port = args.port or DEFAULT_PORT
    if args.background:
        if sys.platform == "win32":
            # Use creationflags to detach from current console
            subprocess.Popen(
                [sys.executable, str(BRIDGE_SCRIPT), "--port", str(port)],
                cwd=ROOT,
                creationflags=subprocess.CREATE_NEW_CONSOLE,
            )
            print(f"Bridge server started in new console on port {port}.")
        else:
            subprocess.Popen(
                [sys.executable, str(BRIDGE_SCRIPT), "--port", str(port)],
                cwd=ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            print(f"Bridge server started in background on port {port}.")
    else:
        try:
            run_python(BRIDGE_SCRIPT, "--port", str(port), check=True)
        except KeyboardInterrupt:
            print("\nBridge server stopped.")


def cmd_build(args):
    """Build a self-contained HTML from a lesson JSON."""
    source = Path(args.source).resolve()
    output = Path(args.output).resolve() if args.output else None
    cmd = [str(source)]
    if output:
        cmd.extend(["--output", str(output)])
    result = run_python(BUILD_SCRIPT, *cmd)
    return result.returncode


def cmd_sync(args):
    """Run INGEST to compile feedback batches into mastery state and plans."""
    result = run_python(INGEST_SCRIPT)
    return result.returncode


def cmd_plan(args):
    """Regenerate the learning plan from current mastery state."""
    cmd = []
    if args.subject:
        cmd.extend(["--subject", args.subject])
    result = run_python(PLANNER_SCRIPT, *cmd)
    return result.returncode


def cmd_workflow(args):
    """Build lesson, start bridge, open browser, then sync and plan."""
    source = Path(args.source).resolve()
    output = Path(args.output).resolve() if args.output else source.with_suffix(".html")

    # Build
    build_result = cmd_build(argparse.Namespace(source=str(source), output=str(output)))
    if build_result != 0:
        print("Build failed; aborting workflow.")
        return build_result

    # Start bridge in background
    cmd_start_bridge(argparse.Namespace(port=args.port or DEFAULT_PORT, background=True))

    # Open browser
    url = output.as_uri()
    print(f"Opening {url}")
    webbrowser.open(url)

    print("\n浏览器已打开。学习结束后按 Enter 同步并生成计划...")
    try:
        input()
    except KeyboardInterrupt:
        print("Workflow cancelled.")
        return 1

    # Sync and plan
    sync_result = cmd_sync(argparse.Namespace())
    if sync_result == 0:
        cmd_plan(argparse.Namespace(subject=args.subject))
    return sync_result


def main():
    parser = argparse.ArgumentParser(description="Lesson board workflow CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    bridge = subparsers.add_parser("start-bridge", help="Start the local bridge server")
    bridge.add_argument("--port", type=int, default=DEFAULT_PORT)
    bridge.add_argument("--background", action="store_true", help="Run in background / new console")

    build = subparsers.add_parser("build", help="Build a self-contained HTML from lesson JSON")
    build.add_argument("source", help="Path to lesson JSON")
    build.add_argument("--output", help="Output HTML path")

    subparsers.add_parser("sync", help="INGEST feedback batches and update state/plan")

    plan = subparsers.add_parser("plan", help="Regenerate learning plan from current state")
    plan.add_argument("--subject", choices=sorted(ALL_SUBJECTS), default=None, help="Generate plan for one subject")

    workflow = subparsers.add_parser("workflow", help="Build + open browser + sync + plan")
    workflow.add_argument("source", help="Path to lesson JSON")
    workflow.add_argument("--output", help="Output HTML path")
    workflow.add_argument("--port", type=int, default=DEFAULT_PORT)
    workflow.add_argument("--subject", choices=sorted(ALL_SUBJECTS), default=None, help="Generate plan for one subject")

    args = parser.parse_args()

    commands = {
        "start-bridge": cmd_start_bridge,
        "build": cmd_build,
        "sync": cmd_sync,
        "plan": cmd_plan,
        "workflow": cmd_workflow,
    }
    code = commands[args.command](args) or 0
    sys.exit(code)


if __name__ == "__main__":
    main()
