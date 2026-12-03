import json
import os
from pathlib import Path

config = {
    "COWCARE_AI_API_URL": os.getenv("COWCARE_AI_API_URL", "").strip().rstrip("/"),
    "VITE_API_URL": os.getenv("VITE_API_URL", "").strip().rstrip("/"),
}
Path("frontend/runtime-config.js").write_text(
    "\n".join(f"window.{key} = {json.dumps(value)};" for key, value in config.items()) + "\n",
    encoding="utf-8",
)
