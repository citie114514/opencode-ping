# multi-ping

**[中文](#中文) · [English](#english)**

A multi-mode network diagnostic skill for AI coding assistants. Test connectivity
from your own machine and from 100–300+ monitoring points worldwide, covering
ICMP ping, TCP ports, website speed, and DNS resolution over IPv4 or IPv6.

一个面向 AI 编码助手的多模式网络诊断 Skill。既支持从**本机**发起测试，也支持通过
**100–300+ 个监测点**发起多地点测试，覆盖 ICMP Ping、TCP 端口、网站测速与 DNS 解析，
并支持 IPv4 / IPv6。

- **Tool-agnostic / 工具无关** — works with opencode, Claude Code, WorkBuddy, Codex,
  Cursor, and any assistant that can run shell commands and read files.
- **Bilingual docs / 中英双语文档** — this README and `SKILL.md` are maintained in both
  languages. Text output can be localized with `--lang zh|en`.

---

## 中文

### 功能一览

| 模式 | 说明 | 实现方式 |
|------|------|----------|
| **本机 ICMP** | 从本机 Ping 目标（IPv4/IPv6） | 系统 `ping` 命令 |
| **多地点 ICMP** | 从 100–300+ 监测点 Ping | ITDOG 或 ping.pe（Playwright CLI 无头浏览器） |
| **TCP Ping** | 测量 TCP 握手延迟（IPv4/IPv6） | 原始 socket 连接 |
| **网站测速** | HTTP/HTTPS 响应耗时，DNS/TCP/TLS/TTFB 分阶段、重定向 | `requests` + socket 探测 |
| **DNS 解析** | A/AAAA/CNAME/MX/NS/TXT/SOA/PTR/CAA，含 CNAME 链 | `dnspython` + 系统解析回退 |

远端服务提供商：

| 提供商 | 覆盖范围 | 工具 |
|--------|----------|------|
| `itdog`（默认） | 以中国大陆为主，300+ 监测点 | ping / ping_ipv6 / tcping / tcping_ipv6 / http / dns |
| `pingpe` | 全球，160+ 监测点（以海外为主） | ping / ping6 / tcp / tcp6 / dig |

### 快速开始

```bash
# 安装依赖
pip install requests dnspython playwright
playwright install chromium

# 一次跑全部测试
python3 scripts/ping.py example.com

# 只测本机 Ping
python3 scripts/ping.py example.com --mode local

# 只测多地点，输出 JSON
python3 scripts/ping.py example.com --mode remote --output json

# 用 ping.pe 替代 ITDOG 做全球多地点测试
python3 scripts/ping.py example.com --mode remote --provider pingpe

# 测指定端口的 TCP（本机 + 多地点 TCPing）
python3 scripts/ping.py example.com:443 --mode tcp

# HTTPS 测速（本机 + 多地点网站测速）
python3 scripts/ping.py https://example.com --mode web

# DNS 解析测试（本机 + 多地点）
python3 scripts/ping.py example.com --mode dns --dns-type MX

# IPv6（使用各平台专用的 IPv6 工具）
python3 scripts/ping.py example.com --mode remote -6

# 输出英文文本报告
python3 scripts/ping.py example.com --mode local --lang en
```

> **Windows 用户**：请把上述命令里的 `python3` 换成 `python`。Windows 上的
> `python3` 通常是 Microsoft Store 的占位符，无法运行脚本。

### 接入你的 AI 助手

本 Skill **不绑定任何单一工具**，只要有能执行 shell 命令、读取文件的 AI 助手即可。

> **只保留一份检出，不要同时放多份副本。**
> 助手会同时在多个目录中按「名称」解析 Skill；如果存在第二份副本，可能命中旧副本，
> 从而静默加载过期的 `SKILL.md`。请**只克隆或检出一份**，再用链接让各个工具都指向它。

#### opencode

```bash
# Windows（无需管理员权限）
New-Item -ItemType Junction -Path "$env:USERPROFILE\.config\opencode\skills\ping" -Target "C:\path\to\multi-ping"

# macOS / Linux
ln -s /path/to/multi-ping ~/.config/opencode/skills/ping
```

用 `/ping example.com` 调用。

#### Claude Code

```bash
# Windows（无需管理员权限）
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\ping" -Target "C:\path\to\multi-ping"

# macOS / Linux
ln -s /path/to/multi-ping ~/.claude/skills/ping
```

Claude Code 会把 `SKILL.md` 当作 Skill 定义读取。可用 `@ping example.com` 或直接自然语言调用。

#### WorkBuddy / Cursor / Codex 等

把 `scripts/` 目录链接或复制到任意位置，然后直接运行：

```bash
python3 /path/to/ping/scripts/ping.py example.com
```

助手会读取本 README 或 `SKILL.md` 了解用法。若你的工具不支持符号链接，请**从最新检出复制一次**，
每次更新后重新复制——不要就地修改副本。若想确认实际加载的是哪一份，可运行
`opencode debug skill` 并查看其报告的 `location`。

### 输出格式

#### 文本模式（默认）

```
  / ping www.baidu.com
  ============================================================

  网络诊断
  ============================================================

  [本机 ICMP]
    10 发 / 10 收
    丢包: 0%
    平均: 21ms
    最快: 21ms
    最慢: 24ms

  [ITDOG 多地点]
    监测点: 306   成功: 304   丢包: 0   超时: 2
    平均: 44ms   最快: <1ms   最慢: 397ms

    区域
    华东        68 节点   平均 17ms
    华北        41 节点   平均 15ms
    华中        33 节点   平均 24ms
    华南        27 节点   平均 20ms
    西南        38 节点   平均 33ms
    西北        31 节点   平均 36ms
    东北        26 节点   平均 28ms
    港澳台       12 节点   平均 41ms
    海外        27 节点   平均 235ms      超时 2

    异常节点
    ! 海外 德国法兰克福                295ms
    ! 海外 南非                    TIMEOUT

  [本机 TCP 443]
    连接成功: 29ms
    最快: 24ms  最慢: 48ms

  [本机 HTTPS 测速]
    HTTP: 200 OK
    DNS: <1ms
    TCP: 25ms
    TLS: 138ms
    TTFB: 486ms
    总耗时: 551ms
    响应大小: 704.8 KB

  [本机 DNS 解析:A]
    响应: 2ms
    - 103.235.46.115
    - 103.235.46.102
    CNAME: www.a.shifen.com -> www.wshifen.com
```

在 `--mode tcp`、`--mode web`、`--mode dns` 下会追加对应的多地点块，例如
`[ITDOG TCPing]`、`[ITDOG 网站测速]`、`[ITDOG DNS]`。

加 `--lang en` 即可得到英文标签（数据与 JSON 键名不变）。

#### JSON 模式

```bash
python3 scripts/ping.py example.com --output json
```

返回完整、可机器解析的数据，包含所有节点、区域汇总、统计与各测试结果。

### 命令行参考

```
usage: ping.py [-h] [--mode {all,local,remote,tcp,web,dns}]
               [--provider {itdog,pingpe,none}] [--count N] [--timeout T]
               [--port N] [--url URL] [--dns-type TYPE] [-4 | -6]
               [--output {text,json}] [--lang {zh,en}] [--show-all] [--debug]
               host

位置参数:
  host                  目标主机、IP 或 URL

选项:
  --mode                测试模式: all|local|remote|tcp|web|dns（默认: all）
  --provider            远端提供商: itdog|pingpe|none（默认: itdog）
  --count N             ICMP 包数（默认: 10）
  --timeout T           超时秒数（默认: 60）
  --port N              TCP 端口（默认: 443）
  --url URL             网站测速的显式 URL
  --dns-type TYPE       DNS 记录类型: A/AAAA/CNAME/MX/NS/TXT/SOA/PTR/CAA（默认: A）
  -4, --ipv4            强制 IPv4（默认）
  -6, --ipv6            强制 IPv6 并使用专用 IPv6 工具
  --output text|json    输出格式（默认: text）
  --lang zh|en          文本报告语言（默认: zh）
  --show-all            在文本输出中显示全部节点
  --debug               输出调试信息
```

### 模式矩阵

| 模式 | 本机 ICMP | 多地点 ICMP | 本机 TCP | 多地点 TCPing | 本机 Web | 多地点 Web | 本机 DNS | 多地点 DNS |
|------|:---------:|:-----------:|:---------:|:-------------:|:--------:|:----------:|:---------:|:----------:|
| `all` | ✓ | ✓ | ✓ | | ✓ | | ✓ | |
| `local` | ✓ | | | | | | | |
| `remote` | | ✓ | | | | | | |
| `tcp` | | | ✓ | ✓ | | | | |
| `web` | | | | | ✓ | ✓ | | |
| `dns` | | | | | | | ✓ | ✓ |

### 多地点测试的实现原理

1. 通过 **Playwright CLI**（`playwright cli`，无头模式）驱动一个持久化的无头 Chromium 会话。
2. 打开对应提供商的工具页 / 命令 URL。
3. 提交目标（ITDOG 用填表 + 点击；ping.pe 用 URL 编码的快捷路径）。
4. 轮询 DOM，直到结果表格完整渲染。
5. 用一次 `eval` 调用提取所有节点的位置、IP、地理信息与延迟。

**ITDOG** 各工具共用同一页面框架（`#host` 输入框 + 结果表格）。**ping.pe** 用子域名映射命令：
`ping.pe/HOST`、`ping6.ping.pe/HOST`、`tcp.ping.pe/HOST:PORT`、`tcp6.ping.pe/HOST:PORT`、`dig.ping.pe/HOST:TYPE`。

> **为什么必须用真实 Chromium**：ITDOG 有反爬措施——结果页会被服务端缓存、并且会周期性弹出
> 汉字点击验证码。因此不能改成直接请求 HTTP 接口，必须驱动真实的无头 Chromium 走完表单流程；
> 验证码出现时脚本会截图并让具备视觉能力的 AI 助手解出点击坐标。

> **注意**：Playwright 仅用于远端数据抓取。本机 ICMP、TCP Ping、网站测速、DNS 测试都不需要 Playwright。

### 区域划分

| 区域 | 省份 |
|------|------|
| 华东 | 上海、江苏、浙江、安徽、福建、江西、山东 |
| 华北 | 北京、天津、河北、山西、内蒙古 |
| 华中 | 湖北、湖南、河南 |
| 华南 | 广东、广西、海南 |
| 西南 | 四川、重庆、贵州、云南、西藏 |
| 西北 | 陕西、甘肃、青海、宁夏、新疆 |
| 东北 | 辽宁、吉林、黑龙江 |
| 港澳台 | 香港、澳门、台湾 |
| 海外 | 所有非中国大陆地区 |

### 测试

```bash
# 单元测试（离线，不需要网络）
pytest tests/ -v

# 集成测试（需要网络）
pytest tests/ -m integration -v

# 或直接跑一次实时诊断并查看 JSON
python3 scripts/ping.py example.com --output json | python -m json.tool
```

GitHub Actions 会在 Linux / Windows / macOS 上跑全部离线单元测试
（[`.github/workflows/tests.yml`](.github/workflows/tests.yml)）。

### 隐私与安全

- 只执行只读的网络测试
- 不存储任何凭据、令牌或敏感数据
- 不使用 SSH、不在远端主机执行命令
- 不做端口扫描（仅测单个端口）
- 不绕过 CAPTCHA——遇到验证码时如实报告并给出替代方案
- Playwright 仅在无头模式下用于远端数据抓取

### 已知限制

- ITDOG 监测点主要在中国大陆；ping.pe 以海外为主
- ICMP Ping 超时**不代表** HTTP/HTTPS 不可用（主机可能封禁 ICMP）
- TCP 443 连通**不代表**网站功能完全正常
- HTTP 失败与 ICMP 失败应分开判断
- 远端提供商需要约 30–90 秒收集全部监测点结果
- IPv6 远端测试要求目标有 AAAA 记录（否则提供商会报 "Unable to resolve"）
- A/AAAA 以外的 DNS 记录类型需要 `dnspython`

### 许可证

MIT

---

## English

### Features

| Mode | Description | Method |
|------|-------------|--------|
| **Local ICMP** | Ping from your machine (IPv4/IPv6) | System `ping` command |
| **Remote ICMP** | Ping from 100–300+ locations | ITDOG or ping.pe (Playwright CLI, headless) |
| **TCP Ping** | Measure TCP handshake latency (IPv4/IPv6) | Raw socket connect |
| **Website Speed** | HTTP/HTTPS response time, DNS/TCP/TLS/TTFB, redirects | `requests` + socket probe |
| **DNS Resolution** | A/AAAA/CNAME/MX/NS/TXT/SOA/PTR/CAA, CNAME chain | `dnspython` + system resolver fallback |

Remote providers:

| Provider | Coverage | Tools |
|----------|----------|-------|
| `itdog` (default) | China-focused, 300+ points | ping / ping_ipv6 / tcping / tcping_ipv6 / http / dns |
| `pingpe` | Global, 160+ points (mostly overseas) | ping / ping6 / tcp / tcp6 / dig |

### Quick Start

```bash
# Install dependencies
pip install requests dnspython playwright
playwright install chromium

# Run all tests
python3 scripts/ping.py example.com

# Local ping only
python3 scripts/ping.py example.com --mode local

# Remote only, JSON output
python3 scripts/ping.py example.com --mode remote --output json

# Global multi-location (ping.pe) instead of ITDOG
python3 scripts/ping.py example.com --mode remote --provider pingpe

# TCP ping a specific port (local + remote TCPing)
python3 scripts/ping.py example.com:443 --mode tcp

# HTTPS speed test (local + remote)
python3 scripts/ping.py https://example.com --mode web

# DNS resolution (local + remote)
python3 scripts/ping.py example.com --mode dns --dns-type MX

# IPv6 (dedicated IPv6 tools)
python3 scripts/ping.py example.com --mode remote -6

# English text report
python3 scripts/ping.py example.com --mode local --lang en
```

> **Windows users:** replace `python3` with `python` in every command above. The
> `python3` command on Windows is usually the Microsoft Store stub and will not
> run the script.

### Integrate with your AI assistant

This skill is **not tied to any single tool**. Install it wherever you run
AI-assisted commands.

> **Keep exactly one checkout. Never run several copies.**
> Assistants resolve a skill *name* against multiple directories at once, so if a
> second copy exists it can win the lookup and silently serve an outdated
> `SKILL.md`. Clone or check out this repository **once**, then point every tool
> at that single directory with a link.

#### opencode

```bash
# Windows (no admin required)
New-Item -ItemType Junction -Path "$env:USERPROFILE\.config\opencode\skills\ping" -Target "C:\path\to\multi-ping"

# macOS / Linux
ln -s /path/to/multi-ping ~/.config/opencode/skills/ping
```

Invoke with `/ping example.com`.

#### Claude Code

```bash
# Windows (no admin required)
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\ping" -Target "C:\path\to\multi-ping"

# macOS / Linux
ln -s /path/to/multi-ping ~/.claude/skills/ping
```

Claude Code reads `SKILL.md` as a skill definition. Invoke with `@ping example.com`
or naturally.

#### WorkBuddy / Cursor / Codex / Others

Link or copy the `scripts/` directory anywhere and invoke directly:

```bash
python3 /path/to/ping/scripts/ping.py example.com
```

Your assistant will read this README or `SKILL.md` for usage instructions. If your
tool does not support links, copy **once** from the newest checkout and re-copy
after every update — never edit a copy in place. To check which copy is actually
loaded, run `opencode debug skill` and compare the reported `location`.

### Output Format

#### Text Mode (default)

```
  / ping www.baidu.com
  ============================================================

  Network diagnostics
  ============================================================

  [Local ICMP]
    10 sent / 10 received
    Loss: 0%
    Avg: 21ms
    Fastest: 21ms
    Slowest: 24ms

  [ITDOG multi-location]
    Points: 306   OK: 304   Loss: 0   Timeout: 2
    Avg: 44ms   Fastest: <1ms   Slowest: 397ms

    Regions
    华东        68 nodes   avg 17ms
    华北        41 nodes   avg 15ms
    ...
    海外        27 nodes   avg 235ms      timeout 2

    Abnormal nodes
    ! 海外 德国法兰克福                295ms
    ! 海外 南非                    TIMEOUT

  [Local TCP 443]
    Connected: 29ms
    Fastest: 24ms  Slowest: 48ms

  [Local HTTPS speed test]
    HTTP: 200 OK
    DNS: <1ms
    TCP: 25ms
    TLS: 138ms
    TTFB: 486ms
    Total: 551ms
    Response size: 704.8 KB

  [Local DNS lookup: A]
    Response: 2ms
    - 103.235.46.115
    - 103.235.46.102
    CNAME: www.a.shifen.com -> www.wshifen.com
```

In `--mode tcp`, `--mode web`, and `--mode dns` the matching remote block is
appended (e.g. `[ITDOG TCPing]`, `[ITDOG web speed]`, `[ITDOG DNS]`).

#### JSON Mode

```bash
python3 scripts/ping.py example.com --output json
```

Returns complete machine-readable data with all nodes, regions, summaries, and
test results. JSON keys are always English regardless of `--lang`.

### CLI Reference

```
usage: ping.py [-h] [--mode {all,local,remote,tcp,web,dns}]
               [--provider {itdog,pingpe,none}] [--count N] [--timeout T]
               [--port N] [--url URL] [--dns-type TYPE] [-4 | -6]
               [--output {text,json}] [--lang {zh,en}] [--show-all] [--debug]
               host

positional arguments:
  host                  Target host, IP, or URL

options:
  --mode                Test mode: all|local|remote|tcp|web|dns (default: all)
  --provider            Remote provider: itdog|pingpe|none (default: itdog)
  --count N             ICMP packet count (default: 10)
  --timeout T           Timeout in seconds (default: 60)
  --port N              TCP port (default: 443)
  --url URL             Explicit URL for web test
  --dns-type TYPE       DNS record type: A/AAAA/CNAME/MX/NS/TXT/SOA/PTR/CAA (default: A)
  -4, --ipv4            Force IPv4 (default)
  -6, --ipv6            Force IPv6 and use dedicated IPv6 tools
  --output text|json    Output format (default: text)
  --lang zh|en          Text report language (default: zh)
  --show-all            Show all remote nodes in text output
  --debug               Enable debug output
```

### Mode matrix

| Mode | Local ICMP | Remote ICMP | Local TCP | Remote TCPing | Local Web | Remote Web | Local DNS | Remote DNS |
|------|:---------:|:-----------:|:---------:|:-------------:|:---------:|:----------:|:---------:|:----------:|
| `all` | ✓ | ✓ | ✓ | | ✓ | | ✓ | |
| `local` | ✓ | | | | | | | |
| `remote` | | ✓ | | | | | | |
| `tcp` | | | ✓ | ✓ | | | | |
| `web` | | | | | ✓ | ✓ | | |
| `dns` | | | | | | | ✓ | ✓ |

### How remote testing works

1. Uses the **Playwright CLI** (`playwright cli`, headless) to drive a persistent
   headless Chromium daemon session.
2. Navigates to the provider's tool page / command URL.
3. Submits the subject (fill + click for ITDOG; URL-encoded shortcut for ping.pe).
4. Polls the DOM until the results table is fully rendered.
5. Extracts every node's location, IP, geo and latency with a single `eval` call.

**ITDOG** tools share one page framework (`#host` input + result table). **ping.pe**
maps a command to a subdomain: `ping.pe/HOST`, `ping6.ping.pe/HOST`,
`tcp.ping.pe/HOST:PORT`, `tcp6.ping.pe/HOST:PORT`, `dig.ping.pe/HOST:TYPE`.

> **Why a real Chromium is required:** ITDOG has anti-bot measures — result pages are
> server-side cached and a character-click captcha appears periodically. Replacing the
> browser with direct HTTP calls is therefore not an option; the skill drives a real
> headless Chromium through the form flow, and on a captcha it screenshots the challenge
> for a vision-capable assistant to solve.

**Note:** Playwright is used only for remote data fetching. Local ICMP ping, TCP
ping, website test, and DNS test do not require Playwright.

### Region Classification

| Region | Provinces |
|--------|-----------|
| 华东 (East China) | Shanghai, Jiangsu, Zhejiang, Anhui, Fujian, Jiangxi, Shandong |
| 华北 (North China) | Beijing, Tianjin, Hebei, Shanxi, Inner Mongolia |
| 华中 (Central China) | Hubei, Hunan, Henan |
| 华南 (South China) | Guangdong, Guangxi, Hainan |
| 西南 (Southwest) | Sichuan, Chongqing, Guizhou, Yunnan, Tibet |
| 西北 (Northwest) | Shaanxi, Gansu, Qinghai, Ningxia, Xinjiang |
| 东北 (Northeast) | Liaoning, Jilin, Heilongjiang |
| 港澳台 (HK/Macau/Taiwan) | Hong Kong, Macau, Taiwan |
| 海外 (Overseas) | All non-China locations |

### Testing

```bash
# Run unit tests (offline, no network required)
pytest tests/ -v

# Run integration tests (requires network)
pytest tests/ -m integration -v

# Or run a live diagnostic as JSON
python3 scripts/ping.py example.com --output json | python -m json.tool
```

GitHub Actions runs the offline unit tests on Linux, Windows and macOS
([`.github/workflows/tests.yml`](.github/workflows/tests.yml)).

### Privacy & Security

- Only performs read-only network tests
- No credentials, tokens, or sensitive data stored
- No SSH, no command execution on remote hosts
- No port scanning (single port only)
- No CAPTCHA bypass — reports and falls back to alternatives
- Playwright runs in headless mode only for remote data fetching

### Limitations

- ITDOG monitoring points are mostly in China; ping.pe is mostly overseas
- ICMP ping timeout does NOT mean HTTP/HTTPS is down (host may block ICMP)
- TCP 443 success does NOT mean the website is fully functional
- HTTP failure and ICMP failure should be analyzed separately
- Remote providers need ~30–90s to collect results from all nodes
- IPv6 remote testing requires the target to have an AAAA record (otherwise the
  provider reports "Unable to resolve")
- DNS record types beyond A/AAAA require `dnspython`

### License

MIT
