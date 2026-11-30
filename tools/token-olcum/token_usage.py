#!/usr/bin/env python3
"""Alt-ajan token ölçümü: soru başına araç çağrısı, bağlam büyümesi, toplam işlenen token, süre.

Claude Code her alt-ajanın dökümünü `<proje>/<oturum>/subagents/agent-*.jsonl` (+ `.meta.json`, `.prefix.json`)
olarak yazar. Bu betik yalnız o dosyaları okur; ajan başlatmaz, ağa çıkmaz, hiçbir şey yazmaz.

Alt komutlar:
  prompts     --questions Q.json --arm ARM [--question Q1]   Ajan aracına yapıştırılacak istemi basar.
  report      --questions Q.json --dir SUBAGENTS_DIR         Soru x kol tablosu (+ doğruluk: beklenen ifadeler).
  fixed-load  [--projects-dir D] [--match METIN]             Ajan türü başına ilk çağrı bağlamı (sabit yük).
  agent       DOSYA...                                       Tek tek ajan dökümleri için ham özet.

Sözleşme: ölçülecek ajanın `description` alanı "<soru kimliği> <kol kimliği>" ile başlar (ör. "Q1 grep").
Ölçütler:
  bağlam büyümesi = son çağrının bağlamı - ilk çağrının bağlamı (bağlam = girdi + önbellek yazma + önbellek okuma);
  toplam işlenen  = her çağrıdaki girdi + önbellek + çıktı toplamı (önbellek okuması dahil);
  sabit yük       = ilk çağrının bağlamı (sistem istemi + araç şemaları + görev metni).
Aynı mesaj kimliğiyle gelen içerik blokları tek çağrı sayılır (kullanım alanı bloklarda tekrarlanır).
Girdi boşsa ya da eşleşme yoksa çıkış 2 (sessiz geçiş yok).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics
import sys
from dataclasses import dataclass, field
from datetime import datetime

EXIT_EMPTY = 2


@dataclass
class AgentRun:
    path: str
    agent_id: str = ""
    agent_type: str = ""
    description: str = ""
    calls: list = field(default_factory=list)  # [(context, processed)]
    tool_calls: int = 0
    tool_names: dict = field(default_factory=dict)
    first_ts: str | None = None
    last_ts: str | None = None
    final_text: str = ""
    prefix_tool_count: int | None = None
    prefix_system_chars: int | None = None

    @property
    def fixed_load(self) -> int:
        return self.calls[0][0] if self.calls else 0

    @property
    def growth(self) -> int:
        return self.calls[-1][0] - self.calls[0][0] if self.calls else 0

    @property
    def processed(self) -> int:
        return sum(p for _, p in self.calls)

    @property
    def seconds(self) -> float:
        if not (self.first_ts and self.last_ts):
            return 0.0
        return (_ts(self.last_ts) - _ts(self.first_ts)).total_seconds()


def _ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _read_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def parse_agent(path: str) -> AgentRun:
    """Bir `agent-*.jsonl` dosyasını AgentRun'a çevirir; usage mesaj kimliğine göre tekilleştirilir."""
    base = path[: -len(".jsonl")]
    meta = _read_json(base + ".meta.json")
    prefix = _read_json(base + ".prefix.json").get("state", {})
    run = AgentRun(
        path=path,
        agent_id=os.path.basename(base).removeprefix("agent-"),
        agent_type=meta.get("agentType", ""),
        description=meta.get("description", ""),
        prefix_tool_count=len(prefix["toolNames"]) if "toolNames" in prefix else None,
        prefix_system_chars=prefix.get("systemCharCount"),
    )
    by_msg: dict[str, dict] = {}
    order: list[str] = []
    seen_tools: set[str] = set()
    last_text_msg = ""
    handback = ""
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            ts = row.get("timestamp")
            if ts:
                run.first_ts = run.first_ts or ts
                run.last_ts = ts
            if row.get("type") != "assistant":
                continue
            msg = row.get("message") or {}
            usage = msg.get("usage")
            mid = msg.get("id")
            if usage and mid:
                if mid not in by_msg:
                    order.append(mid)
                by_msg[mid] = usage
            content = msg.get("content")
            if isinstance(content, list):
                texts = []
                for block in content:
                    if block.get("type") == "tool_use" and block.get("id") not in seen_tools:
                        seen_tools.add(block["id"])
                        name = block.get("name", "?")
                        if name == "SubagentHandback":  # tipli ajanların son raporu: araç çağrısı değil, cevap
                            handback = (block.get("input") or {}).get("message", "")
                            continue
                        run.tool_calls += 1
                        run.tool_names[name] = run.tool_names.get(name, 0) + 1
                    elif block.get("type") == "text":
                        texts.append(block.get("text", ""))
                if texts:
                    last_text_msg = "\n".join(texts)
    run.final_text = handback or last_text_msg
    for mid in order:
        u = by_msg[mid]
        inp = u.get("input_tokens", 0) or 0
        cc = u.get("cache_creation_input_tokens", 0) or 0
        cr = u.get("cache_read_input_tokens", 0) or 0
        out = u.get("output_tokens", 0) or 0
        run.calls.append((inp + cc + cr, inp + cc + cr + out))
    return run


def find_agent_files(directory: str) -> list[str]:
    return sorted(glob.glob(os.path.join(directory, "agent-*.jsonl")))


def load_questions(path: str) -> dict:
    data = _read_json(path)
    if not data.get("questions") or not data.get("arms"):
        sys.exit(f"{path}: 'questions' ve 'arms' dolu olmalı")
    return data


def match_run(run: AgentRun, qid: str, arm: str) -> bool:
    words = run.description.lower().split()
    return len(words) >= 2 and words[0] == qid.lower() and words[1] == arm.lower()


def facts_found(run: AgentRun, expect: list[str]) -> tuple[int, int]:
    text = run.final_text.lower()
    return sum(1 for e in expect if any(alt.lower() in text for alt in e.split("|"))), len(expect)


def fmt_k(n: float) -> str:
    return f"{n / 1000:.1f}k"


def cmd_prompts(args) -> int:
    data = load_questions(args.questions)
    arm = next((a for a in data["arms"] if a["id"] == args.arm), None)
    if arm is None:
        sys.exit(f"bilinmeyen kol: {args.arm} (var: {', '.join(a['id'] for a in data['arms'])})")
    qs = [q for q in data["questions"] if not args.question or q["id"] == args.question]
    if not qs:
        sys.exit(f"soru bulunamadı: {args.question}")
    for q in qs:
        print(f"--- description: {q['id']} {arm['id']}")
        print(f"{q['text']}\n\n{arm['rule']}\n")
    return 0


def cmd_report(args) -> int:
    data = load_questions(args.questions)
    files = find_agent_files(args.dir)
    if not files:
        print(f"{args.dir}: agent-*.jsonl yok", file=sys.stderr)
        return EXIT_EMPTY
    runs = [parse_agent(f) for f in files]
    header = ["Soru", "Kol", "Çağrı", "Araç", "Sabit yük", "Bağlam büyümesi", "Toplam işlenen", "Süre", "Doğruluk"]
    rows = []
    totals: dict[str, list] = {}
    matched = 0
    missing: list[str] = []
    for q in data["questions"]:
        for arm in data["arms"]:
            hits = [r for r in runs if match_run(r, q["id"], arm["id"])]
            if not hits:
                missing.append(f"{q['id']} {arm['id']}")
            for r in hits:
                matched += 1
                got, want = facts_found(r, q.get("expect", []))
                rows.append([q["id"], arm["id"], str(len(r.calls)), str(r.tool_calls), fmt_k(r.fixed_load),
                             fmt_k(r.growth), fmt_k(r.processed), f"{r.seconds:.0f} sn", f"{got}/{want}"])
                t = totals.setdefault(arm["id"], [0, 0, 0, 0.0, 0, 0])
                t[0] += r.tool_calls
                t[1] += r.growth
                t[2] += r.processed
                t[3] += r.seconds
                t[4] += got
                t[5] += want
    if matched == 0:
        print("açıklaması '<soru> <kol>' ile eşleşen ajan yok", file=sys.stderr)
        return EXIT_EMPTY
    if missing:  # eksik hücreyle kol toplamı farklı soru kümelerini karşılaştırır: toplam basma, hata ver
        _print_table(header, rows)
        print("eksik (soru kol): " + ", ".join(missing) + " — TOPLAM basılmadı; açıklaması '<soru> <kol>' olan ajan yok",
              file=sys.stderr)
        return EXIT_EMPTY
    for arm_id, t in totals.items():
        rows.append(["TOPLAM", arm_id, "", str(t[0]), "", fmt_k(t[1]), fmt_k(t[2]), f"{t[3]:.0f} sn", f"{t[4]}/{t[5]}"])
    _print_table(header, rows)
    return 0


def cmd_fixed_load(args) -> int:
    root = args.projects_dir or os.path.join(os.path.expanduser("~"), ".claude", "projects")
    files = glob.glob(os.path.join(root, "*", "*", "subagents", "agent-*.jsonl"))
    if args.match:
        files = [f for f in files if args.match.lower() in f.lower()]
    if not files:
        print(f"{root}: eşleşen alt-ajan dökümü yok", file=sys.stderr)
        return EXIT_EMPTY
    groups: dict[str, list[AgentRun]] = {}
    for f in files:
        run = parse_agent(f)
        if run.calls:
            groups.setdefault(run.agent_type or "?", []).append(run)
    header = ["Ajan türü", "n", "İlk çağrı bağlamı (medyan)", "min", "maks", "Araç sayısı", "Sistem karakteri"]
    rows = []
    for name, runs in sorted(groups.items()):
        loads = [r.fixed_load for r in runs]
        tools = [r.prefix_tool_count for r in runs if r.prefix_tool_count is not None]
        sysc = [r.prefix_system_chars for r in runs if r.prefix_system_chars is not None]
        rows.append([name, str(len(runs)), fmt_k(statistics.median(loads)), fmt_k(min(loads)), fmt_k(max(loads)),
                     str(int(statistics.median(tools))) if tools else "-",
                     str(int(statistics.median(sysc))) if sysc else "-"])
    _print_table(header, rows)
    return 0


def cmd_agent(args) -> int:
    missing = [p for p in args.files if not os.path.isfile(p)]
    if missing:
        print("yok: " + ", ".join(missing), file=sys.stderr)
        return EXIT_EMPTY
    header = ["Ajan", "Tür", "Açıklama", "Çağrı", "Araç", "Sabit yük", "Bağlam büyümesi", "Toplam işlenen", "Süre"]
    rows = []
    for p in args.files:
        r = parse_agent(p)
        rows.append([r.agent_id[:8], r.agent_type, r.description, str(len(r.calls)), str(r.tool_calls),
                     fmt_k(r.fixed_load), fmt_k(r.growth), fmt_k(r.processed), f"{r.seconds:.0f} sn"])
    _print_table(header, rows)
    return 0


def _print_table(header: list[str], rows: list[list[str]]) -> None:
    print("| " + " | ".join(header) + " |")
    print("|" + "|".join("---" for _ in header) + "|")
    for row in rows:
        print("| " + " | ".join(row) + " |")


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):  # Windows konsolu cp1252 olabilir; tablo Türkçe
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompts")
    p.add_argument("--questions", required=True)
    p.add_argument("--arm", required=True)
    p.add_argument("--question")
    p.set_defaults(fn=cmd_prompts)
    p = sub.add_parser("report")
    p.add_argument("--questions", required=True)
    p.add_argument("--dir", required=True)
    p.set_defaults(fn=cmd_report)
    p = sub.add_parser("fixed-load")
    p.add_argument("--projects-dir")
    p.add_argument("--match")
    p.set_defaults(fn=cmd_fixed_load)
    p = sub.add_parser("agent")
    p.add_argument("files", nargs="+")
    p.set_defaults(fn=cmd_agent)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
