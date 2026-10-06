"""Verificacion rapida del payload antes de compilar el instalador."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


REQUIRED_FILES = (
    "Home.py",
    "run_app.py",
    "launcher.pyw",
    "assets/logos/logo_ria.ico",
    "runtime/py311/pythonw.exe",
    "start_services.py",
    "schema_sqlite.sql",
    ".env",
    "runtime/py310/python.exe",
    "runtime/py311/python.exe",
    "runs/pose/yolo11s_pose_raton_v4/weights/best.pt",
    "data/models/lstm_grooming_yolo/grooming_lstm.keras",
    "data/models/lstm_grooming_yolo/scaler.pkl",
    "data/models/lstm_grooming_yolo/metadata.json",
    "data/simba_projects/grooming_thigmotaxis_yolo/models/generated_models/Grooming.sav",
    "data/simba_projects/grooming_thigmotaxis_yolo/models/generated_models/Thigmotaxis.sav",
    "data/simba_projects/grooming_thigmotaxis_yolo/project_folder/project_config.ini",
    "reportes/Manual de Usario TT 2026-A155.pdf",
)

# torch y tensorflow enlazan contra el runtime de Visual C++, que no viene en
# un Windows recien instalado. Se despliegan junto a cada python.exe para no
# depender de vc_redist.x64.exe, cuya instalacion exige administrador.
REQUIRED_VC_RUNTIME = ("msvcp140.dll", "msvcp140_1.dll", "vcruntime140.dll", "vcruntime140_1.dll")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("payload", type=Path)
    args = parser.parse_args()
    root = args.payload.resolve()

    required = list(REQUIRED_FILES)
    for runtime_name in ("py310", "py311"):
        for dll_name in REQUIRED_VC_RUNTIME:
            required.append(f"runtime/{runtime_name}/{dll_name}")

    missing = [relative for relative in required if not (root / relative).is_file()]
    if missing:
        for relative in missing:
            print(f"[MISSING] {relative}")
        return 2

    # Al arrancar, la app reescribe la config de SimBA con rutas absolutas. Si
    # alguien ejecuto la app desde el payload, esas rutas (con el usuario de
    # la PC de desarrollo) acabarian dentro del instalador.
    simba_config = root / "data/simba_projects/grooming_thigmotaxis_yolo/project_folder/project_config.ini"
    config_text = simba_config.read_text(encoding="utf-8", errors="replace")
    if "__TT_INSTALL_ROOT__" not in config_text or str(root).lower() in config_text.lower():
        print(f"[DIRTY] {simba_config.relative_to(root)} contiene rutas locales; ejecuta build_offline.ps1 para regenerarla")
        return 3

    environment = os.environ.copy()
    environment.update(
        DB_BACKEND="sqlite",
        TT_OFFLINE_INSTALL="1",
        TT_APP_DATA_DIR=str(root / "_smoke_data"),
        PYTHONIOENCODING="utf-8",
    )
    checks = (
        (
            root / "runtime/py311/python.exe",
            "from pathlib import Path; "
            "import streamlit, sqlalchemy, bcrypt, cv2, torch; "
            "from ultralytics import YOLO; "
            "from src.db.connection import init_db; assert init_db(); "
            "root=Path.cwd(); YOLO(str(root/'runs/pose/yolo11s_pose_raton_v4/weights/best.pt'))",
        ),
        (
            root / "runtime/py310/python.exe",
            "from pathlib import Path; import pickle, simba, tables, cv2, sklearn; "
            "from tensorflow.keras.models import load_model; root=Path.cwd(); "
            "load_model(root/'data/models/lstm_grooming_yolo/grooming_lstm.keras'); "
            "[pickle.load(open(root/'data/simba_projects/grooming_thigmotaxis_yolo/models/generated_models'/name,'rb')) "
            "for name in ('Grooming.sav','Thigmotaxis.sav')]",
        ),
    )
    for executable, expression in checks:
        print(f"[CHECK] {executable.parent.name}")
        subprocess.run(
            [str(executable), "-c", expression],
            cwd=root,
            env=environment,
            check=True,
            timeout=180,
        )

    print("[OK] Payload offline completo y runtimes importables")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
