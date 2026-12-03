# -*- coding: utf-8 -*-
"""
Local ICMP Ping using system ping command.
Windows: ping.exe, Linux/macOS: ping
"""

import platform
import re
import subprocess
import sys
from typing import Optional

from utils import LocalPingResult


def _ping_command() -> str:
    return "ping"


def _console_encoding() -> str:
    """Byte encoding used by the system ``ping`` output.

    Windows ``ping.exe`` writes in the console OEM code page (e.g. cp936 on
    zh-CN), which differs from Python's locale codec and mojibakes the
    localized labels. GetOEMCP() returns that page. Everywhere else ``ping``
    writes UTF-8 (or the locale encoding for LC_ALL=C); UTF-8 with
    ``errors="replace"`` is the safe default there.
    """
    if platform.system() == "Windows":
        try:
            import ctypes

            oem = ctypes.windll.kernel32.GetOEMCP()
            if oem:
                return f"cp{oem}"
        except Exception:
            pass
    return "utf-8"


def _ping_arg_variants(target: str, count: int, timeout: int, ipv6: bool = False) -> list:
    """Return candidate ping commands, most preferred first."""
    system = platform.system().lower()
    if system == "windows":
        base = ["ping.exe"]
        return [base + (["-6"] if ipv6 else []) + ["-n", str(count), "-w", str(timeout * 1000), target]]
    if ipv6:
        # iputils ping supports -6; macOS / older systems provide ping6.
        return [
            ["ping", "-6", "-c", str(count), "-W", str(timeout), target],
            ["ping6", "-c", str(count), "-W", str(timeout), target],
        ]
    return [["ping", "-c", str(count), "-W", str(timeout), target]]


def _ping_args(target: str, count: int, timeout: int, ipv6: bool = False) -> list:
    """Return the preferred ping command for the current platform."""
    return _ping_arg_variants(target, count, timeout, ipv6)[0]


def _parse_windows_ping(output: str) -> Optional[dict]:
    """Parse Windows ping output.

    Accepts both English and localized output. On a zh-CN Windows the summary
    reads "已发送 = 10，已接收 = 10，丢失 = 0" / "最短 = 15ms，最长 = 24ms，
    平均 = 18ms"; matching only the English labels made every local test report
    "Failed to parse ping output".
    """
    # English: "Packets: Sent = 10, Received = 10, Lost = 0 (0% loss),"
    # zh-CN:   "数据包: 已发送 = 10，已接收 = 10，丢失 = 0 (0% 丢失)，"
    m = re.search(
        r'(?:Sent|已发送)\s*=\s*(\d+).*?(?:Received|已接收)\s*=\s*(\d+)'
        r'.*?(?:Lost|丢失)\s*=\s*(\d+)',
        output, re.DOTALL,
    )
    if not m:
        return None
    sent = int(m.group(1))
    received = int(m.group(2))
    lost = int(m.group(3))
    loss_pct = (lost / sent * 100) if sent > 0 else 0.0

    # English: "Minimum = 15ms, Maximum = 24ms, Average = 18ms"
    # zh-CN:   "最短 = 15ms，最长 = 24ms，平均 = 18ms"
    min_ms = max_ms = avg_ms = None
    m2 = re.search(
        r'(?:Minimum|最短)\s*=\s*(\d+)ms.*?(?:Maximum|最长)\s*=\s*(\d+)ms'
        r'.*?(?:Average|平均)\s*=\s*(\d+)ms',
        output, re.DOTALL,
    )
    if m2:
        min_ms = float(m2.group(1))
        max_ms = float(m2.group(2))
        avg_ms = float(m2.group(3))

    return {
        "sent": sent,
        "received": received,
        "loss_percent": loss_pct,
        "min_ms": min_ms,
        "max_ms": max_ms,
        "avg_ms": avg_ms,
    }


def _parse_linux_ping(output: str) -> Optional[dict]:
    """Parse Linux/macOS ping output."""
    # rtt min/avg/max/mdev = 15.123/18.456/24.789/2.345 ms
    m = re.search(r'rtt\s+min/avg/max/mdev\s*=\s*([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)\s*ms', output)
    if m:
        min_ms = float(m.group(1))
        avg_ms = float(m.group(2))
        max_ms = float(m.group(3))
    else:
        # macOS format: round-trip min/avg/max/stddev = 15.123/18.456/24.789/2.345 ms
        m = re.search(r'round-trip\s+min/avg/max/stddev\s*=\s*([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)\s*ms', output)
        if m:
            min_ms = float(m.group(1))
            avg_ms = float(m.group(2))
            max_ms = float(m.group(3))
        else:
            min_ms = max_ms = avg_ms = None

    # 10 packets transmitted, 10 received, 0% packet loss
    m2 = re.search(r'(\d+)\s+(?:packets?\s+)?transmitted.*?(\d+)\s+received.*?([\d.]+)%\s+(?:packet\s+)?loss', output)
    if m2:
        sent = int(m2.group(1))
        received = int(m2.group(2))
        loss_pct = float(m2.group(3))
    else:
        # Try: 10 packets transmitted, 10 received, 0% packet loss, time 9012ms
        m3 = re.search(r'(\d+)\s+(?:packets?\s+)?transmitted.*?(\d+)\s+received', output)
        sent = int(m3.group(1)) if m3 else 0
        received = int(m3.group(2)) if m3 else 0
        loss_pct = ((sent - received) / sent * 100) if sent > 0 else 0.0

    return {
        "sent": sent,
        "received": received,
        "loss_percent": loss_pct,
        "min_ms": min_ms,
        "max_ms": max_ms,
        "avg_ms": avg_ms,
    }


def _resolve_host(target: str, ipv6: bool = False) -> str:
    """Try to resolve hostname to an IP for display."""
    import socket
    family = socket.AF_INET6 if ipv6 else socket.AF_UNSPEC
    try:
        infos = socket.getaddrinfo(target, None, family, socket.SOCK_STREAM)
        return infos[0][4][0]
    except socket.gaierror:
        return target


def local_ping(target: str, count: int = 10, timeout: int = 5,
               ipv6: bool = False) -> LocalPingResult:
    """
    Execute a local ICMP ping and return structured result.

    When ``ipv6`` is true the system's dedicated IPv6 ping is used
    (``ping -6`` on Windows, ``ping -6``/``ping6`` elsewhere).
    """
    result = LocalPingResult(target=target)

    try:
        result.resolved_ip = _resolve_host(target, ipv6=ipv6)
    except Exception:
        result.resolved_ip = target

    proc = None
    variants = _ping_arg_variants(target, count, timeout, ipv6)
    try:
        for cmd in variants:
            try:
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    timeout=timeout * count + 10,
                )
                break
            except FileNotFoundError:
                proc = None
                continue

        if proc is None:
            result.error = "ping command not found"
            return result

        # Decode with the console's actual code page. With text=True Python
        # decodes using the parent process locale, which mixes up the OEM code
        # page (e.g. cp936 on zh-CN Windows) and turns the Chinese labels into
        # mojibake before they can be parsed.
        encoding = _console_encoding()
        stdout = proc.stdout.decode(encoding, errors="replace")
        stderr = proc.stderr.decode(encoding, errors="replace")
        output = stdout + "\n" + stderr
        result.raw_output = output.strip()

        system = platform.system()
        if system == "Windows":
            parsed = _parse_windows_ping(output)
        else:
            parsed = _parse_linux_ping(output)

        if parsed:
            result.sent = parsed["sent"]
            result.received = parsed["received"]
            result.loss_percent = parsed["loss_percent"]
            result.min_ms = parsed["min_ms"]
            result.max_ms = parsed["max_ms"]
            result.avg_ms = parsed["avg_ms"]
        else:
            result.error = "Failed to parse ping output"

    except subprocess.TimeoutExpired:
        result.error = "ping command timed out"
    except Exception as e:
        result.error = str(e)

    return result
