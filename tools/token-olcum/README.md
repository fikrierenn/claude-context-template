# token-olcum — alt-ajan token ölçümü

**Ne:** Claude Code'un yazdığı alt-ajan dökümlerinden (`~/.claude/projects/<proje>/<oturum>/subagents/agent-*.jsonl`) araç çağrısı,
sabit yük, bağlam büyümesi, toplam işlenen token ve süreyi çıkarır. Yalnız okur: ajan başlatmaz, ağa çıkmaz, hiçbir şey yazmaz.
Yalnız Python 3.10+ standart kütüphanesi. Depoya/projeye özgü yol yok; proje klasörü ve soru dosyası argümandır.

**Neden:** "Şu araç/kural token tasarrufu sağlar" iddiası ölçülmeden kurala girmez. Kaynak: NexusFlow #272 (`scripts/token_usage.py`,
#279). Bu araç o ölçümün evrensel hâlidir; ölçüm = taze alt-ajan + gerçek token sayısı.

## Ölçütler

| Ölçüt | Tanım |
|---|---|
| Sabit yük | İlk çağrının bağlamı (sistem istemi + araç şemaları + proje talimatları + görev metni) |
| Bağlam büyümesi | Son çağrının bağlamı − ilk çağrının bağlamı (iş sırasında okunan/üretilen) |
| Toplam işlenen | Her çağrıdaki girdi + önbellek yazma + önbellek okuma + çıktı toplamı |
| Araç | `tool_use` sayısı (tipli ajanın `SubagentHandback` çağrısı cevaptır, sayılmaz) |
| Doğruluk | Soru dosyasındaki `expect` ifadelerinin ajanın son cevabında geçme oranı |

Bağlam = girdi + önbellek yazma + önbellek okuma. Aynı mesaj kimliğiyle tekrarlanan kullanım bloğu tek çağrı sayılır.

## Kullanım

Merkezin yolu `<merkez>` (bu repo: `D:/Dev/claude-context-template`).

```powershell
# 1) Geçmiş dökümlerden ajan türü başına sabit yük (token harcamaz)
python <merkez>/tools/token-olcum/token_usage.py fixed-load [--match <proje-adı-parçası>] [--projects-dir <dizin>]

# 2) Tek tek döküm özeti
python <merkez>/tools/token-olcum/token_usage.py agent <agent-*.jsonl> ...

# 3) Kol karşılaştırma: istemi bas → ajan aracına yapıştır → raporla
python <merkez>/tools/token-olcum/token_usage.py prompts --questions sorular.json --arm base [--question Q1]
python <merkez>/tools/token-olcum/token_usage.py report  --questions sorular.json --dir <oturum>/subagents
```

Çıkış kodu 2 = girdi boş / eşleşme yok (sessiz geçiş yok). Test: `python test_token_usage.py` (0 = geçti).

## Kolları nasıl karşılaştırılır

1. **Soru dosyası** yaz (`ornek-sorular.json` biçimi): 2–3 soru, her birinin doğru cevabı koşudan ÖNCE `expect` olarak yazılı.
   `arms[].rule` ajan isteminin sonuna eklenir; **kolları ayıran tek şey bu kural olmalı** (aynı model, aynı soru, taze ajan).
2. Her (soru × kol) için `prompts` ile istemi bas, **taze** bir alt-ajana ver. Ajanın `description` alanı `<soru> <kol>`
   olmalı (ör. `Q1 base`) — `report` eşleşmeyi buna göre yapar.
3. `report` tablosunu oku: kazanç ölçütü **bağlam büyümesi**ndeki düşüş + doğruluk aynı. Tablodaki TOPLAM satırı kol başınadır.
4. Karar: kazanç yoksa araç/kural eklenmez (NexusFlow'da kod haritası, Python pyright ve TS LSP bu yüzden bırakıldı).

**Sınırlar:** her hücre n=1 ise gürültü ±%10–15; bu bandın içindeki farkı kazanç sayma. Ölçüm tek projede yapıldıysa kuralda o proje
adı ve "n=1" yazılı kalır.

## Bilinen noktalar

- `fixed-load` tüm geçmişi okur; BT-FIKRI'da 2.905 döküm ≈35 sn sürdü (01.12.2026). `--match` ile daralt.
- Ajan türü `?` = `.meta.json` yazılmamış eski döküm (türü bilinmiyor).
- Sabit yük proje talimatlarına (CLAUDE.md + içe aldıkları) bağlı olabilir: aynı ajan türü projeden projeye ≈10k–110k çıkabilir
  (BT-FIKRI, 01.12.2026). Bu bir **gözlem**; nedeni ayrıca ölçülmedi.
