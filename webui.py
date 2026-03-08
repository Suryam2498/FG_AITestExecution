import argparse
import importlib.util
import os
import subprocess
import sys
from pathlib import Path


REQUIRED_MODULES = ("gradio", "dotenv")


def _in_project_venv(python_path: Path, project_root: Path) -> bool:
    if os.name == "nt":
        expected = project_root / ".venv" / "Scripts" / "python.exe"
    else:
        expected = project_root / ".venv" / "bin" / "python"
    return python_path.resolve() == expected.resolve()


def _get_project_venv_python(project_root: Path) -> Path:
    if os.name == "nt":
        return project_root / ".venv" / "Scripts" / "python.exe"
    return project_root / ".venv" / "bin" / "python"


def _missing_required_modules() -> list[str]:
    return [name for name in REQUIRED_MODULES if importlib.util.find_spec(name) is None]


def _ensure_runtime_environment() -> None:
    project_root = Path(__file__).resolve().parent
    current_python = Path(sys.executable)
    missing = _missing_required_modules()
    if not missing:
        return

    venv_python = _get_project_venv_python(project_root)
    if venv_python.exists() and not _in_project_venv(current_python, project_root):
        if os.environ.get("WEBUI_SKIP_VENV_REEXEC") != "1":
            env = os.environ.copy()
            # Prevent accidental re-launch loops if the venv is broken.
            env["WEBUI_SKIP_VENV_REEXEC"] = "1"
            result = subprocess.run([str(venv_python), *sys.argv], env=env, check=False)
            raise SystemExit(result.returncode)

    missing_text = ", ".join(missing)
    raise SystemExit(
        f"Missing required modules: {missing_text}. Activate .venv and run `pip install -r requirements.txt`."
    )


def main():
    _ensure_runtime_environment()

    from dotenv import load_dotenv
    from src.webui.interface import theme_map, create_ui

    load_dotenv()

    parser = argparse.ArgumentParser(description="FG AMI Browser Agent")
    parser.add_argument("--ip", type=str, default="127.0.0.1", help="IP address to bind to")
    parser.add_argument("--port", type=int, default=7788, help="Port to listen on")
    parser.add_argument("--theme", type=str, default="Ocean", choices=theme_map.keys(), help="Theme to use for the UI")
    args = parser.parse_args()

    demo = create_ui(theme_name=args.theme)
    demo.queue().launch(server_name=args.ip, server_port=args.port)


if __name__ == '__main__':
    main()
