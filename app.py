import os
import sys
import json
import subprocess
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

# Import logic from lunar.py
import lunar  # Make sure 'lunar.py' is in the same directory or in the module path

SETTINGS_PATH = "settings.json"

app = FastAPI(title="Kut Milz AI")

# Allow all origins for CORS; tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/status")
def status():
    return {"status": "online"}

@app.post("/launch-game")
def launch_game():
    try:
        subprocess.Popen(["C:\\Program Files\\Bloodstrike\\Bloodstrike.exe"])
        return {"message": "Bloodstrike launched successfully"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/files")
def list_files(path: Optional[str] = None):
    base_dir = os.path.expanduser("~")
    target_dir = os.path.abspath(path) if path else base_dir
    if not target_dir.startswith(base_dir):
        return JSONResponse(status_code=403, content={"error": "Access denied"})
    try:
        items = []
        for entry in os.scandir(target_dir):
            items.append({
                "name": entry.name,
                "is_file": entry.is_file(),
                "is_dir": entry.is_dir(),
            })
        return {"path": target_dir, "items": items}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/files/download")
def download_file(path: str):
    base_dir = os.path.expanduser("~")
    file_path = os.path.abspath(path)
    if not file_path.startswith(base_dir):
        return JSONResponse(status_code=403, content={"error": "Access denied"})
    if not os.path.isfile(file_path):
        return JSONResponse(status_code=404, content={"error": "File not found"})
    return FileResponse(file_path)

@app.get("/settings")
def get_settings():
    if not os.path.exists(SETTINGS_PATH):
        settings = {
            "aim": {
                "enabled": False,
                "strength": 0.5,
                "lock_on": "head",  # Options: head, chest, leg
            },
            "tracker": {
                "enabled": False,
                "aggression": 0.5
            },
            "ui": {
                "show_overlay_icon": True
            }
        }
        with open(SETTINGS_PATH, "w") as f:
            json.dump(settings, f, indent=2)
    else:
        with open(SETTINGS_PATH, "r") as f:
            settings = json.load(f)
    return settings

@app.post("/settings")
async def update_settings(request: Request):
    data = await request.json()
    try:
        with open(SETTINGS_PATH, "w") as f:
            json.dump(data, f, indent=2)
        return {"message": "Settings updated", "settings": data}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/lunar/setup")
def run_setup(xy_sens: float, targeting_sens: float):
    try:
        # Replicate the setup logic from lunar.py
        path = "lib/config"
        if not os.path.exists(path):
            os.makedirs(path)
        sensitivity_settings = {
            "xy_sens": xy_sens,
            "targeting_sens": targeting_sens,
            "xy_scale": 10 / xy_sens,
            "targeting_scale": 1000 / (targeting_sens * xy_sens)
        }
        with open('lib/config/config.json', 'w') as outfile:
            json.dump(sensitivity_settings, outfile)
        return {"message": "Sensitivity configuration complete", "settings": sensitivity_settings}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# Example: Proxy basic Aimbot actions if available at module level (requires import in lunar.py)
@app.post("/aimbot/update-status")
def aimbot_update_status():
    try:
        if hasattr(lunar, "Aimbot"):
            lunar.Aimbot.update_status_aimbot()
            return {"message": "Aimbot status updated"}
        return JSONResponse(status_code=400, content={"error": "Aimbot class not loaded"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/aimbot/clean-up")
def aimbot_clean_up():
    try:
        if hasattr(lunar, "Aimbot"):
            lunar.Aimbot.clean_up()
            return {"message": "Aimbot cleaned up"}
        return JSONResponse(status_code=400, content={"error": "Aimbot class not loaded"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# You can run this API with: uvicorn app:app --host 0.0.0.0 --port 8000
