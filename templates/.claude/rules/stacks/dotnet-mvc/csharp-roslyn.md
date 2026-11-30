---
paths:
  - "**/*.cs"
---

# C# — çağıran / başvuru / tanım soruları: Roslyn, ana oturumda

_Ölçüm: NexusFlow #272 (30.11.2026), n=1: ana oturumda tek `find_callers` çağrısı 4/4 çağıranı verdi (≈0,25k token); aynı soru
alt-ajanda 9–26k bağlam büyümesi + sabit yük. Roslyn'in alt-ajanda kazancı ölçülemedi: büyüme −%6 (gürültü içinde), işlenen +%22._

Roslyn MCP (`cwm-roslyn-navigator`) bağlıysa, C# çağıran/başvuru/tanım sorusunda **ajan açma**: ana oturumda tek
`find_callers` / `find_references` / `find_symbol` çağrısı yap. Grep yalnız SQL dizeleri ve düz metin için.

- Alt-ajan içinde Roslyn kullanımını kurala bağlama: kazancı ölçülmedi.
- Roslyn ana çalışma kopyasını indeksler; worktree'de dal farklıysa sonucu `Read` ile doğrula.
- Roslyn minimal API / ham SQL halkalarını görmez (çağrı yolu SQL'e uzanıyorsa o halka için Grep/Read).
