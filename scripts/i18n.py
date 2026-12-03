"""
Minimal text-output translations for the two supported display languages.

Only the human-readable report is translated; JSON output keys stay English
so machine consumers are unaffected. Locale applies to *output* only — tests
are always run against both languages regardless of ``--lang``.
"""

from typing import Dict

LANGUAGES = ("zh", "en")

_STRINGS: Dict[str, Dict[str, str]] = {
    "zh": {
        "title": "网络诊断",
        "local_icmp": "本机 ICMP",
        "sent_received": "{sent} 发 / {received} 收",
        "loss": "丢包: {value}",
        "avg": "平均: {value}",
        "fastest": "最快: {value}",
        "slowest": "最慢: {value}",
        "error": "错误: {value}",
        "monitor_points": "监测点: {total}   成功: {success}   丢包: {loss}   超时: {timeout}",
        "regions": "区域",
        "nodes_unit": "节点",
        "avg_short": "平均 {value}",
        "region_loss": "丢包 {n}",
        "region_timeout": "超时 {n}",
        "node": "节点",
        "response_ip": "响应IP",
        "detail": "详情",
        "abnormal_nodes": "异常节点",
        "more_abnormal": "... 其余 {n} 个异常节点",
        "no_abnormal": "未发现明显异常",
        "no_data": "无数据",
        "local_tcp": "本机 TCP {port}",
        "connect_ok": "连接成功: {value}",
        "connect_failed": "连接失败: {value}",
        "local_web": "本机 HTTPS 测速",
        "status": "HTTP: {code} {text}",
        "total_time": "总耗时: {value}",
        "response_size": "响应大小: {value}",
        "redirects": "重定向: {n} 次",
        "local_dns": "本机 DNS 解析:{rtype}",
        "response": "响应: {value}",
        "no_records": "无记录",
        "total_records": "... 共 {n} 条",
        "hint": "提示: {value}",
        "errors": "错误",
        "failed": "FAILED",
        "dns_connect_phase": "(DNS {dns} / 连接 {conn})",
    },
    "en": {
        "title": "Network diagnostics",
        "local_icmp": "Local ICMP",
        "sent_received": "{sent} sent / {received} received",
        "loss": "Loss: {value}",
        "avg": "Avg: {value}",
        "fastest": "Fastest: {value}",
        "slowest": "Slowest: {value}",
        "error": "Error: {value}",
        "monitor_points": "Points: {total}   OK: {success}   Loss: {loss}   Timeout: {timeout}",
        "regions": "Regions",
        "nodes_unit": "nodes",
        "avg_short": "avg {value}",
        "region_loss": "loss {n}",
        "region_timeout": "timeout {n}",
        "node": "Node",
        "response_ip": "Resolved IP",
        "detail": "Detail",
        "abnormal_nodes": "Abnormal nodes",
        "more_abnormal": "... and {n} more abnormal nodes",
        "no_abnormal": "No obvious abnormalities",
        "no_data": "No data",
        "local_tcp": "Local TCP {port}",
        "connect_ok": "Connected: {value}",
        "connect_failed": "Failed: {value}",
        "local_web": "Local HTTPS speed test",
        "status": "HTTP: {code} {text}",
        "total_time": "Total: {value}",
        "response_size": "Response size: {value}",
        "redirects": "Redirects: {n}",
        "local_dns": "Local DNS lookup: {rtype}",
        "response": "Response: {value}",
        "no_records": "No records",
        "total_records": "... {n} records total",
        "hint": "Note: {value}",
        "errors": "Errors",
        "failed": "FAILED",
        "dns_connect_phase": "(DNS {dns} / connect {conn})",
    },
}


def resolve_lang(value: str) -> str:
    """Map an --lang value or locale string to a supported language code."""
    if not value:
        return "zh"
    value = value.lower()
    if value.startswith(("zh", "cn", "chinese")):
        return "zh"
    if value.startswith(("en", "english")):
        return "en"
    return value if value in LANGUAGES else "zh"


def t(lang: str, key: str, **kwargs) -> str:
    """Translate ``key`` for ``lang`` and apply ``str.format`` kwargs."""
    lang = resolve_lang(lang)
    template = _STRINGS.get(lang, _STRINGS["zh"]).get(key, key)
    try:
        return template.format(**kwargs)
    except (KeyError, IndexError):
        return template
