import platform
from pathlib import Path

import psutil


def bytes_to_gb(value: int) -> float:
    """Convert bytes into gigabytes."""
    return round(value / (1024 ** 3), 2)


def get_hardware_info() -> dict:
    """Collect hardware information from the host computer."""

    memory = psutil.virtual_memory()

    project_root = Path(__file__).resolve().parents[2]
    disk = psutil.disk_usage(str(project_root))

    return {
        "operating_system": platform.system(),
        "os_version": platform.release(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "total_ram_gb": bytes_to_gb(memory.total),
        "available_ram_gb": bytes_to_gb(memory.available),
        "ram_usage_percent": memory.percent,
        "total_storage_gb": bytes_to_gb(disk.total),
        "available_storage_gb": bytes_to_gb(disk.free),
        "storage_usage_percent": disk.percent,
    }