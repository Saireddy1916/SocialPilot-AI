import shutil
import subprocess


def run_command(command: list[str]) -> str:
    """Execute a system command and return its output."""

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )

    return result.stdout


def get_ffmpeg_info() -> dict:
    """Detect FFmpeg and its video processing capabilities."""

    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")

    if not ffmpeg_path:
        return {
            "status": "not_installed",
            "ffmpeg_available": False,
            "ffprobe_available": bool(ffprobe_path),
            "message": "FFmpeg was not found in the system PATH.",
        }

    try:
        version_output = run_command(
            [ffmpeg_path, "-version"]
        )

        encoder_output = run_command(
            [ffmpeg_path, "-hide_banner", "-encoders"]
        )

        acceleration_output = run_command(
            [ffmpeg_path, "-hide_banner", "-hwaccels"]
        )

        encoder_names = set()

        for line in encoder_output.splitlines():
            parts = line.split()

            if len(parts) >= 2 and len(parts[0]) == 6:
                encoder_names.add(parts[1])

        return {
            "status": "success",
            "ffmpeg_available": True,
            "ffprobe_available": bool(ffprobe_path),
            "ffmpeg_path": ffmpeg_path,
            "ffprobe_path": ffprobe_path,
            "version": version_output.splitlines()[0],

            "video_encoders": {
                "h264_cpu": "libx264" in encoder_names,
                "h265_cpu": "libx265" in encoder_names,
                "nvidia_h264": "h264_nvenc" in encoder_names,
                "amd_h264": "h264_amf" in encoder_names,
                "intel_h264": "h264_qsv" in encoder_names,
                "av1_cpu": "libsvtav1" in encoder_names,
            },

            "audio_encoders": {
                "aac": "aac" in encoder_names,
                "mp3": "libmp3lame" in encoder_names,
                "opus": "libopus" in encoder_names,
            },

            "hardware_acceleration_methods": [
                line.strip()
                for line in acceleration_output.splitlines()
                if line.strip()
                and not line.startswith(
                    "Hardware acceleration methods:"
                )
            ],

            "hardware_encoding_verified": False,
        }

    except (
        subprocess.SubprocessError,
        OSError,
        ValueError,
        IndexError,
    ):
        return {
            "status": "error",
            "ffmpeg_available": True,
            "ffprobe_available": bool(ffprobe_path),
            "message": "Unable to inspect FFmpeg capabilities.",
        }