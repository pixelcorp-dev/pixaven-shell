"""Live system information for the pixaven Settings dashboard.

Reads CPU, GPU, memory, battery, disk and uptime from /proc and /sys with the
Python standard library only. Every function returns safe values when a sensor
is missing, so the dashboard also works in a VM or on a desktop without a GPU.
"""

from __future__ import annotations

import os
import platform
import shutil
import socket
import subprocess
from pathlib import Path

VENDOR_NAMES = {
    "0x10de": "NVIDIA",
    "0x1002": "AMD",
    "0x8086": "Intel",
    "0x1af4": "Virtio GPU",
    "0x1234": "QEMU GPU",
    "0x15ad": "VMware GPU",
}

_CPU_PREV = {"total": 0, "idle": 0}
_GPU_NAME: str | None = None
_GPU_CACHE: dict | None = None


def _read(path: Path, default: str = "") -> str:
    try:
        return path.read_text(errors="replace").strip()
    except OSError:
        return default


def _read_int(path: Path) -> int | None:
    try:
        return int(_read(path))
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------------ CPU

def cpu_model() -> str:
    for line in _read(Path("/proc/cpuinfo")).splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.processor() or "CPU"


def cpu_cores() -> int:
    return os.cpu_count() or 0


def cpu_usage() -> float | None:
    """Percent CPU load since the last call (None on the first call)."""
    try:
        parts = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
        nums = [int(x) for x in parts]
        idle = nums[3] + (nums[4] if len(nums) > 4 else 0)
        total = sum(nums)
    except (OSError, ValueError, IndexError):
        return None
    prev = _CPU_PREV
    _CPU_PREV["total"], _CPU_PREV["idle"] = total, idle
    delta_total = total - prev["total"]
    delta_idle = idle - prev["idle"]
    if prev["total"] == 0 or delta_total <= 0:
        return None
    return max(0.0, min(100.0, (1.0 - delta_idle / delta_total) * 100.0))


def _temps() -> list[tuple[str, str, float]]:
    found: list[tuple[str, str, float]] = []
    for hwmon in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        name = _read(hwmon / "name").lower()
        for f in sorted(hwmon.glob("temp*_input")):
            val = _read_int(f)
            if val is None:
                continue
            label = _read(f.with_name(f.name.replace("_input", "_label"))).lower()
            temp = val / 1000.0
            if 0 < temp < 150:
                found.append((name, label, temp))
    if not found:
        for zone in sorted(Path("/sys/class/thermal").glob("thermal_zone*")):
            val = _read_int(zone / "temp")
            if val:
                temp = val / 1000.0
                if 0 < temp < 150:
                    found.append((_read(zone / "type").lower(), "", temp))
    return found


def cpu_temp() -> float | None:
    temps = _temps()
    for hint in ("coretemp", "k10temp", "zenpower", "cpu_thermal", "cpu", "soc"):
        for name, label, temp in temps:
            if hint in name or hint in label:
                return temp
    return temps[0][2] if temps else None


# ------------------------------------------------------------------------ GPU

def _gpu_name(vendor: str, device: str) -> str:
    global _GPU_NAME
    if _GPU_NAME is not None:
        return _GPU_NAME
    model = None
    lspci = shutil.which("lspci")
    if lspci:
        try:
            res = subprocess.run([lspci], capture_output=True, text=True, timeout=4)
            for line in res.stdout.splitlines():
                low = line.lower()
                if "vga compatible controller" in low or "3d controller" in low or "display controller" in low:
                    if ":" in line:
                        model = line.split(":", 1)[1].strip()
                        model = model.split("(rev", 1)[0].strip()
                        break
        except (OSError, subprocess.SubprocessError):
            model = None
    _GPU_NAME = model or VENDOR_NAMES.get(vendor, "GPU")
    return _GPU_NAME


def _gpu_temp() -> float | None:
    for name, label, temp in _temps():
        if any(k in name or k in label for k in ("amdgpu", "nouveau", "nvidia", "radeon", "i915", "intel_gpu")):
            return temp
    return None


def _nvidia_smi() -> tuple[float | None, float | None, int | None, int | None]:
    exe = shutil.which("nvidia-smi")
    if not exe:
        return None, None, None, None
    try:
        res = subprocess.run(
            [exe, "--query-gpu=utilization.gpu,temperature.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=4,
        )
        first = res.stdout.strip().splitlines()[0]
        util, temp, used, total = [p.strip() for p in first.split(",")[:4]]
        return float(util), float(temp), int(float(used)) * 1024 * 1024, int(float(total)) * 1024 * 1024
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None, None, None, None


def gpu_info() -> dict:
    """Return name, usage %, temp °C and VRAM bytes when the GPU reports them."""
    global _GPU_CACHE
    cards = []
    for card in sorted(Path("/sys/class/drm").glob("card[0-9]*")):
        if "-" in card.name:
            continue
        dev = card / "device"
        if not dev.exists():
            continue
        cards.append((card, dev, _read(dev / "vendor"), _read(dev / "device")))
    if not cards:
        nv_util, nv_temp, nv_used, nv_total = _nvidia_smi()
        if nv_util is not None:
            return {"name": "NVIDIA GPU", "usage": nv_util, "temp": nv_temp, "vram_used": nv_used, "vram_total": nv_total}
        return {"name": "No GPU found", "usage": None, "temp": None, "vram_used": None, "vram_total": None}

    # Pick the first discrete card (NVIDIA or AMD) when there are two GPUs.
    cards.sort(key=lambda c: 0 if c[2] in ("0x10de", "0x1002") else 1)
    card, dev, vendor, device = cards[0]
    name = _gpu_name(vendor, device)
    usage = None
    busy = _read_int(dev / "gpu_busy_percent")
    if busy is not None:
        usage = float(busy)
    temp = _gpu_temp()
    vram_total = _read_int(dev / "mem_info_vram_total")
    vram_used = _read_int(dev / "mem_info_vram_used")
    if vendor == "0x10de" and (usage is None or temp is None or vram_total is None):
        nv_util, nv_temp, nv_used, nv_total = _nvidia_smi()
        usage = usage if usage is not None else nv_util
        temp = temp if temp is not None else nv_temp
        vram_used = vram_used if vram_used is not None else nv_used
        vram_total = vram_total if vram_total is not None else nv_total
    return {"name": name, "usage": usage, "temp": temp, "vram_used": vram_used, "vram_total": vram_total}


# --------------------------------------------------------------------- memory

def memory_info() -> dict:
    data: dict[str, int] = {}
    for line in _read(Path("/proc/meminfo")).splitlines():
        key, _, rest = line.partition(":")
        parts = rest.split()
        if parts:
            try:
                data[key] = int(parts[0]) * 1024
            except ValueError:
                continue
    total = data.get("MemTotal", 0)
    available = data.get("MemAvailable", data.get("MemFree", 0))
    used = max(0, total - available)
    swap_total = data.get("SwapTotal", 0)
    swap_free = data.get("SwapFree", 0)
    return {
        "total": total,
        "used": used,
        "percent": (used / total * 100.0) if total else 0.0,
        "swap_total": swap_total,
        "swap_used": max(0, swap_total - swap_free),
    }


# -------------------------------------------------------------------- battery

def battery_info() -> dict | None:
    try:
        supplies = sorted(Path("/sys/class/power_supply").glob("BAT*"))
    except OSError:
        return None
    for bat in supplies:
        capacity = _read_int(bat / "capacity")
        if capacity is None:
            continue
        status = _read(bat / "status") or "Unknown"
        power = _read_int(bat / "power_now")
        return {"capacity": capacity, "status": status, "power": (power / 1e6) if power else None}
    return None


# ----------------------------------------------------------------------- disk

def disk_info(path: str = "/") -> dict | None:
    try:
        st = os.statvfs(path)
        total = st.f_frsize * st.f_blocks
        free = st.f_frsize * st.f_bavail
        used = max(0, total - free)
        return {"total": total, "used": used, "free": free, "percent": (used / total * 100.0) if total else 0.0}
    except OSError:
        return None


# --------------------------------------------------------------------- simple

def kernel_version() -> str:
    return platform.release()


def hostname() -> str:
    return socket.gethostname()


def uptime_text() -> str:
    try:
        secs = int(float(_read(Path("/proc/uptime"), "0").split()[0]))
    except (ValueError, IndexError):
        secs = 0
    days, rem = divmod(secs, 86400)
    hours, rem = divmod(rem, 3600)
    mins = rem // 60
    if days:
        return f"{days}d {hours}h {mins}m"
    if hours:
        return f"{hours}h {mins}m"
    return f"{mins}m"


def fmt_bytes(value: float | int | None) -> str:
    if value is None:
        return "—"
    n = float(value)
    if n < 1024:
        return f"{int(n)} B"
    for unit in ("KiB", "MiB", "GiB", "TiB"):
        n /= 1024.0
        if abs(n) < 1024 or unit == "TiB":
            return f"{n:.1f} {unit}"
    return f"{n:.1f} EiB"
