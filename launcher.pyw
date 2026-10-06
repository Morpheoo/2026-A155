"""Acceso directo de TT Ratones 2026 sin consola visible.

Sustituye al antiguo launcher.vbs: Windows 11 ya no incluye VBScript en todas
las instalaciones y muchas PCs administradas bloquean Windows Script Host.

El acceso directo ejecuta este archivo con pythonw.exe (sin ventana). Desde
aqui se lanza run_app.py con python.exe y CREATE_NO_WINDOW: el servidor obtiene
una consola invisible que heredan sus subprocesos (SimBA, ffmpeg, taskkill),
asi que tampoco abren ventanas negras durante el analisis.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
PYTHON = APP_DIR / "runtime" / "py311" / "python.exe"
LOG_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "TT_Ratones_2026" / "logs"


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ, TT_SILENT="1")

    with open(LOG_DIR / "launcher.log", "ab") as log:
        subprocess.Popen(
            [str(PYTHON), str(APP_DIR / "run_app.py")],
            cwd=str(APP_DIR),
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )


if __name__ == "__main__":
    main()
