"""
Single Instance Lock
Ensures only one instance of the bot can run at a time on this machine.
Uses a TCP socket bound to a local port as a lock mechanism.
"""
import socket
import sys
import os

# Use a unique port unlikely to clash with anything else
_LOCK_PORT = 47893
_lock_socket = None


def ensure_single_instance():
    """
    Tries to bind a local socket to a unique port.
    If it fails, another instance is already running — kill it or exit.
    """
    global _lock_socket
    _lock_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    _lock_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)

    try:
        _lock_socket.bind(("127.0.0.1", _LOCK_PORT))
        _lock_socket.listen(1)
        print("[SingleInstance] ✅ Lock acquired. Bot starting...")
    except OSError:
        print(
            "[SingleInstance] ❌ Another instance of the bot is already running!\n"
            "                    Please close the other terminal/process first.\n"
            "                    Killing this duplicate instance now..."
        )
        sys.exit(1)
