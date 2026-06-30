"""Status table formatter."""

from __future__ import annotations


def print_status_table(data: dict) -> None:
    """Print a simple table of provider/platform statuses."""
    print("\n  Providers:")
    for name, info in data.get("providers", {}).items():
        status = info.get("status", "unknown")
        version = info.get("version", "?")
        print(f"    {name:15s} {version:10s} [{status}]")

    print("\n  Platforms:")
    for name, info in data.get("platforms", {}).items():
        status = info.get("status", "unknown")
        connected = "connected" if info.get("connected") else "disconnected"
        print(f"    {name:15s} [{status}] {connected}")
    print()
