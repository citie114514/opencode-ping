# -*- coding: utf-8 -*-
"""Tests for Windows ping output parsing, both English and localized."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from local_ping import _parse_windows_ping

EN_OUTPUT = """
Pinging example.com [104.20.23.154] with 32 bytes of data:
Reply from 104.20.23.154: bytes=32 time=235ms TTL=49

Ping statistics for 104.20.23.154:
    Packets: Sent = 2, Received = 2, Lost = 0 (0% loss),
Approximate round trip times in milli-seconds:
    Minimum = 235ms, Maximum = 240ms, Average = 237ms
"""

# zh-CN Windows (cp936): the labels are localized.
ZH_OUTPUT = """
正在 Ping example.com [104.20.23.154] 具有 32 字节的数据:
来自 104.20.23.154 的回复: 字节=32 时间=235ms TTL=49

104.20.23.154 的 Ping 统计信息:
    数据包: 已发送 = 2，已接收 = 2，丢失 = 0 (0% 丢失)，
往返行程的估计时间(以毫秒为单位):
    最短 = 235ms，最长 = 240ms，平均 = 237ms
"""

# zh-CN partial loss, no minimum/maximum line for a zero-reply case.
ZH_TIMEOUT = """
正在 Ping 10.255.255.1 具有 32 字节的数据:
请求超时。

10.255.255.1 的 Ping 统计信息:
    数据包: 已发送 = 2，已接收 = 0，丢失 = 2 (100% 丢失)，
"""


class TestWindowsPingParse:
    def test_english(self):
        p = _parse_windows_ping(EN_OUTPUT)
        assert p is not None
        assert (p["sent"], p["received"], p["loss_percent"]) == (2, 2, 0.0)
        assert (p["min_ms"], p["max_ms"], p["avg_ms"]) == (235.0, 240.0, 237.0)

    def test_chinese(self):
        p = _parse_windows_ping(ZH_OUTPUT)
        assert p is not None
        assert (p["sent"], p["received"], p["loss_percent"]) == (2, 2, 0.0)
        assert (p["min_ms"], p["max_ms"], p["avg_ms"]) == (235.0, 240.0, 237.0)

    def test_chinese_total_loss(self):
        p = _parse_windows_ping(ZH_TIMEOUT)
        assert p is not None
        assert (p["sent"], p["received"], p["loss_percent"]) == (2, 0, 100.0)
        assert p["avg_ms"] is None

    def test_unparseable(self):
        assert _parse_windows_ping("Bad command or file name.") is None
