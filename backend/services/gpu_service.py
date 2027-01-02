import json
import platform
import subprocess


def identify_vendor(gpu_name: str) -> str:
    """Identify the GPU manufacturer."""

    name = gpu_name.lower()

    if "nvidia" in name:
        return "NVIDIA"

    elif "amd" in name or "radeon" in name:
        return "AMD"

    elif "intel" in name:
        return "Intel"

    else:
        return "Unknown"


def get_gpu_info() -> dict:
    """Detect graphics adapters on Windows."""

    if platform.system() != "Windows":
        return {
            "status": "unsupported",
            "gpu_detected": None,
            "gpus": [],
            "message": "GPU detection is currently Windows-only.",
        }

    command = (
        "Get-CimInstance Win32_VideoController | "
        "Select-Object Name, DriverVersion, AdapterRAM | "
        "ConvertTo-Json -Compress"
    )

    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command,
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=True,
        )

        raw_data = result.stdout.strip()

        if not raw_data:
            return {
                "status": "success",
                "gpu_detected": False,
                "gpus": [],
            }

        gpu_data = json.loads(raw_data)

        if isinstance(gpu_data, dict):
            gpu_data = [gpu_data]

        gpus = []

        for gpu in gpu_data:
            name = gpu.get("Name") or "Unknown GPU"
            adapter_ram = gpu.get("AdapterRAM")

            gpus.append({
                "name": name,
                "vendor": identify_vendor(name),
                "driver_version": gpu.get("DriverVersion"),
                "reported_adapter_ram_gib": (
                    round(adapter_ram / (1024 ** 3), 2)
                    if adapter_ram else None
                ),
                "ai_acceleration_verified": False,
            })

        return {
            "status": "success",
            "gpu_detected": bool(gpus),
            "gpus": gpus,
        }

    except (
        subprocess.SubprocessError,
        OSError,
        ValueError,
    ):
        return {
            "status": "error",
            "gpu_detected": None,
            "gpus": [],
            "message": "Unable to retrieve GPU information.",
        }