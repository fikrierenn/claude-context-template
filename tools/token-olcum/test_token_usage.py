#!/usr/bin/env python3
"""token_usage.py için regresyon senaryoları. Çalıştırma: python test_token_usage.py (çıkış 0 = hepsi geçti)."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import token_usage as tu  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):  # Windows konsolu cp1252 olabilir; çıktı Türkçe
    sys.stdout.reconfigure(encoding="utf-8")

failures: list[str] = []


def check(name: str, cond: bool) -> None:
    if not cond:
        failures.append(name)


def msg(mid: str, inp: int, cc: int, cr: int, out: int, blocks: list, ts: str) -> str:
    return json.dumps({"type": "assistant", "timestamp": ts, "message": {
        "id": mid, "content": blocks,
        "usage": {"input_tokens": inp, "cache_creation_input_tokens": cc, "cache_read_input_tokens": cr, "output_tokens": out}}})


def write_agent(d: Path, agent_id: str, description: str, rows: list[str], agent_type: str = "code-explorer") -> Path:
    p = d / f"agent-{agent_id}.jsonl"
    p.write_text("\n".join(rows) + "\n", encoding="utf-8")
    (d / f"agent-{agent_id}.meta.json").write_text(
        json.dumps({"agentType": agent_type, "description": description}), encoding="utf-8")
    (d / f"agent-{agent_id}.prefix.json").write_text(
        json.dumps({"state": {"toolNames": ["Read", "Grep", "Glob", "Bash", "SubagentHandback"], "systemCharCount": 3000}}), encoding="utf-8")
    return p


def run_cli(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = tu.main(list(argv))
    return rc, out.getvalue(), err.getvalue()


with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    tool = lambda i, n: [{"type": "tool_use", "id": i, "name": n, "input": {}}]  # noqa: E731
    rows = [
        json.dumps({"type": "user", "timestamp": "2026-11-30T05:00:00.000Z", "message": {"content": "q"}}),
        # Aynı mesaj kimliği iki blokta tekrarlanır: tek çağrı sayılmalı.
        msg("m1", 2, 10000, 0, 100, tool("t1", "Grep"), "2026-11-30T05:00:05.000Z"),
        msg("m1", 2, 10000, 0, 100, tool("t2", "Read"), "2026-11-30T05:00:05.100Z"),
        msg("m2", 3, 0, 10500, 200, tool("t3", "Read"), "2026-11-30T05:00:10.000Z"),
        msg("m3", 1, 0, 14000, 50, tool("h1", "SubagentHandback") if False else
            [{"type": "tool_use", "id": "h1", "name": "SubagentHandback", "input": {"message": "answer A:445 B:465"}}],
            "2026-11-30T05:00:20.000Z"),
    ]
    p = write_agent(d, "aaa", "Q1 base", rows)
    r = tu.parse_agent(str(p))
    check("calls deduped by message id", len(r.calls) == 3)
    check("tool calls exclude handback", r.tool_calls == 3 and "SubagentHandback" not in r.tool_names)
    check("fixed load = first context", r.fixed_load == 10002)
    check("growth = last - first", r.growth == 14001 - 10002)
    check("processed sums context+output", r.processed == (10002 + 100) + (10503 + 200) + (14001 + 50))
    check("seconds from timestamps", abs(r.seconds - 20.0) < 0.01)
    check("handback is final text", "445" in r.final_text)
    check("prefix tool count", r.prefix_tool_count == 5 and r.prefix_system_chars == 3000)

    qf = d / "q.json"
    qf.write_text(json.dumps({
        "questions": [{"id": "Q1", "text": "t", "expect": ["445", "x|465", "missing"]}],
        "arms": [{"id": "base", "rule": "r"}]}), encoding="utf-8")
    rc, out, _ = run_cli("report", "--questions", str(qf), "--dir", str(d))
    check("report ok", rc == 0 and "Q1 | base" in out)
    check("report facts 2/3 with alternation", "2/3" in out)

    # Yapılandırılmış (soru x kol) çiftlerinden biri eksikse TOPLAM basılmaz, çıkış 2.
    qf2 = d / "q2.json"
    qf2.write_text(json.dumps({
        "questions": [{"id": "Q1", "text": "t", "expect": ["445"]}],
        "arms": [{"id": "base", "rule": "r"}, {"id": "arac", "rule": "r"}]}), encoding="utf-8")
    rc, out, err = run_cli("report", "--questions", str(qf2), "--dir", str(d))
    check("report missing arm cell fails", rc == tu.EXIT_EMPTY and "Q1 arac" in err and "TOPLAM" not in out)

    rc, _, err = run_cli("report", "--questions", str(qf), "--dir", str(d / "yok"))
    check("report empty dir fails", rc == tu.EXIT_EMPTY)
    write_agent(d, "bbb", "baska aciklama", rows)
    (d / "agent-aaa.meta.json").write_text(json.dumps({"agentType": "x", "description": "Q9 base"}), encoding="utf-8")
    (d / "agent-bbb.meta.json").write_text(json.dumps({"agentType": "x", "description": "zzz"}), encoding="utf-8")
    rc, _, err = run_cli("report", "--questions", str(qf), "--dir", str(d))
    check("report no matching description fails", rc == tu.EXIT_EMPTY)

    rc, out, _ = run_cli("prompts", "--questions", str(qf), "--arm", "base")
    check("prompts prints description line", rc == 0 and "description: Q1 base" in out)
    try:
        run_cli("prompts", "--questions", str(qf), "--arm", "nope")
        check("unknown arm exits", False)
    except SystemExit:
        pass

    # fixed-load: <kök>/<proje>/<oturum>/subagents/agent-*.jsonl
    sub = d / "proj" / "sess" / "subagents"
    sub.mkdir(parents=True)
    write_agent(sub, "ccc", "x", rows, agent_type="code-explorer")
    rc, out, _ = run_cli("fixed-load", "--projects-dir", str(d))
    check("fixed-load groups by agent type", rc == 0 and "code-explorer" in out and "10.0k" in out)
    rc, _, _ = run_cli("fixed-load", "--projects-dir", str(d / "bos"))
    check("fixed-load empty fails", rc == tu.EXIT_EMPTY)

if failures:
    print("BAŞARISIZ:", ", ".join(failures))
    sys.exit(1)
print("token_usage: tüm senaryolar geçti")
