"""
Shared Playwright CLI plumbing for remote multi-location adapters.

Both the ITDOG and ping.pe adapters drive a headless Chromium through the
`playwright cli` command (a separate subprocess call per action against a
persistent daemon session).

ITDOG has anti-bot measures (click-captcha, cached result pages), so a real
headless Chromium is required — there is no plain-HTTP shortcut.

Every test runs in its own **named session** (`-s=<name>`), so concurrent runs
never kill each other's browser. The old `kill-all` approach did exactly that:
a second invocation would tear down the first one's session mid-test.
"""

import json
import os
import shutil
import subprocess

# Some environments ship the Python `playwright` package (subcommands behind a
# `cli` layer) and others only the npm `playwright-cli` (subcommands directly).
# Set these explicitly to override the auto-detection.
PLAYWRIGHT_CLI = os.environ.get("PLAYWRIGHT_CLI", "")
PLAYWRIGHT_CLI_SUBCMD = os.environ.get("PLAYWRIGHT_CLI_SUBCMD", None)

# Extra args placed before the subcommand (e.g. ["-s=<session>"]).
_SESSION_ARGS = []


class BrowserError(Exception):
    """Raised when a playwright cli command fails."""


def _resolve_cli():
    """Find a usable playwright CLI and whether it needs the `cli` layer."""
    if PLAYWRIGHT_CLI:
        return PLAYWRIGHT_CLI, ("cli" if PLAYWRIGHT_CLI_SUBCMD is None else PLAYWRIGHT_CLI_SUBCMD)

    # The Python package exposes `playwright` with an explicit `cli` subcommand.
    exe = shutil.which("playwright")
    if exe:
        return exe, "cli"

    # The npm package is `playwright-cli` and takes subcommands directly.
    for name in ("playwright-cli", "playwright-cli.cmd"):
        exe = shutil.which(name)
        if exe:
            return exe, ""

    # Fall back to the bare name so the failure names the real problem.
    return "playwright", "cli"


def use_session(name):
    """Route every subsequent call to a named browser session.

    Named sessions are independent: closing one does not touch another, so
    concurrent tests (or another agent) are never interrupted.
    """
    global _SESSION_ARGS
    _SESSION_ARGS = [f"-s={name}"] if name else []


def run_cli(args, timeout=180):
    """Run a `playwright cli` subcommand and return its raw stdout."""
    cli, subcmd = _resolve_cli()
    cmd = [cli]
    if subcmd:
        cmd.append(subcmd)
    # `-s=<session>` is an option of the `cli` layer, so it must come *after*
    # the `cli` word — `playwright -s=x cli open` is rejected.
    cmd += _SESSION_ARGS
    cmd += list(args)
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if proc.returncode != 0:
        raise BrowserError(
            f"playwright cli {' '.join(args[:2])} failed (rc={proc.returncode}): "
            f"{proc.stderr.strip() or proc.stdout.strip()}"
        )
    return proc.stdout.strip()


def eval_json(js):
    """Evaluate JS on the page and return the parsed JSON value.

    `--raw` prints the value as a single JSON document (a JSON string for a JS
    string, a JSON object for an object). Decode once. The previous
    double-decode only worked when the payload itself was a JSON string, so
    every object/array result silently became None.
    """
    out = run_cli(["eval", js, "--raw"])
    if not out:
        return None
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return None


def eval_json_string(js):
    """Like eval_json, for JS that returns ``JSON.stringify(...)``.

    The page hands back a *string* of JSON, so the value needs a second decode
    to become the object/array the caller expects.
    """
    value = eval_json(js)
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    return value


def open_browser():
    """Ensure the browser session for this run is running."""
    run_cli(["open"], timeout=60)


def close_browser():
    """Close only this run's browser session (best effort)."""
    try:
        run_cli(["close"], timeout=30)
    except Exception:  # noqa: BLE001
        pass


def host_for_url(host):
    """Wrap a bare IPv6 literal in brackets for use in URLs / host:port strings."""
    if host.startswith("[") or ":" not in host:
        return host
    return f"[{host}]"
