"""
Single Instance Lock
Ensures only one instance of the bot can run at a time on this machine.
Uses a TCP socket bound to a local port as a lock mechanism.
No external dependencies - must stay self-contained.
"""
import socket
import sys
import json
import time
import uuid

# region agent log
_DEBUG_LOG_PATH = "debug-a38472.log"
_DEBUG_SESSION_ID = "a38472"


def _dbg(run_id: str, hypothesis_id: str, location: str, message: str, data: dict | None = None) -> None:
    try:
        payload = {
            "sessionId": _DEBUG_SESSION_ID,
            "runId": run_id,
            "hypothesisId": hypothesis_id,
            "location": location,
            "message": message,
            "data": data or {},
            "timestamp": int(time.time() * 1000),
            "id": f"log_{int(time.time()*1000)}_{uuid.uuid4().hex[:8]}",
        }
        with open(_DEBUG_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception:
        pass

# endregion

# Use a unique port unlikely to clash with anything else
_LOCK_PORT = 47893
_lock_socket = None


def ensure_single_instance():
    global _lock_socket
    _lock_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    _lock_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)

    try:
        _dbg("pre-fix", "H1", "single_instance.py:ensure_single_instance", "Attempting to bind lock port", {"port": _LOCK_PORT})
        _lock_socket.bind(("127.0.0.1", _LOCK_PORT))
        _lock_socket.listen(1)
        _dbg("pre-fix", "H1", "single_instance.py:ensure_single_instance", "Lock acquired", {"port": _LOCK_PORT})
        print("[SingleInstance] Lock acquired. Bot starting...")
    except OSError as e:
        _dbg("pre-fix", "H2", "single_instance.py:ensure_single_instance", "Lock bind failed", {"port": _LOCK_PORT, "errorType": type(e).__name__, "error": str(e)})
        print(
            "[SingleInstance] Another instance of the bot is already running!\n"
            "                 Please close the other terminal first.\n"
            "                 Killing this duplicate instance now..."
        )
        sys.exit(1)
