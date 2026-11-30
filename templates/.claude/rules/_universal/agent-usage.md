# Agent Kullanım Disiplini (Ana Ajan Delegasyonu)

_Ana ajanın işleri alt-ajanlara (subagent) NASIL dağıtacağını ve hangi model katmanını seçeceğini tanımlar. Amaç: doğru iş → doğru ajan → doğru model. `paths:` yok — compact sonrası survive._

## 1. Temel İlke

**`general-purpose`'u varsayılan yapma.** Her iş için en dar kapsamlı, en uygun özelleşmiş (tipli) ajanı seç. Tipli ajan yoksa: kısa işi ana oturumda yap (§7); iş spawn'ın sabit yükünü ödeyecek kadar büyükse `general-purpose` kullan **ama model'i işe göre `model` parametresiyle elle ata** — varsayılana bırakma.

## 2. Model Katmanı Seçimi (ZORUNLU farklılaştırma)

| Model | Ne zaman | Örnek iş |
|---|---|---|
| **haiku** | Mekanik, deterministik, düşük-muhakeme; çok sayıda hızlı tarama | dosya/sembol arama, build/test çalıştır, şema diff, commit-split, basit grep raporu |
| **sonnet** | Dengeli analiz + üretim; orta muhakeme | mimari blueprint, kod review (kural uyumu), web çok-kaynak tarama, orta karmaşık keşif |
| **opus** | Derin muhakeme, çok-adımlı, yüksek-risk, ince hatalı sonuç pahalı | güvenlik review, silent-failure avı, veri-doğruluğu denetimi, derin domain araştırması, mimari karar |

**Kural:** Bir Agent/Task çağrısında model'i bilinçli seç. Şüphedeysen göreve göre yukarı/aşağı kaydır; eşit harcama (her şeye opus / her şeye general-purpose) yasak.

## 3. İş → Ajan Matrisi (proje agent setine göre uyarla)

| İş türü | Tipik ajan | Model |
|---|---|---|
| "X nerede / Y referansı / keşif" | `code-explorer` | haiku |
| Yeni feature/modül mimari blueprint | `code-architect` | sonnet |
| Uncommitted'i commit'lere böl | `commit-splitter` | haiku |
| Güvenlik denetimi (injection/XSS/CSRF/IDOR/secret) | `security-reviewer` | opus |
| Silent failure / error handling denetimi | `silent-failure-hunter` | opus |
| Kural-uyum kod review | `code-reviewer` | sonnet |
| Build derle + hata/uyarı say | `build-validator` | haiku |
| Test çalıştır + raporla | `test-runner` | haiku |
| Hiçbiri uymuyor (genel çok-adımlı) | `general-purpose` | işe göre elle ata |

## 4. Paralellik ve Fan-out

- Bağımsız işleri **tek mesajda paralel** başlat (birden çok Agent çağrısı).
- Aynı türden çok sayıda hedef (N dosya/N modül) varsa: her birine ayrı dar-kapsamlı haiku/sonnet ajan; sonucu ana ajan sentezler.
- Büyük çok-fazlı orkestrasyon (onlarca ajan) sadece kullanıcı açıkça "workflow" derse veya ultracode açıksa.

## 5. Salt-Okuma Disiplini

- Araştırma/denetim ajanlarına **yazma tool'u verme** (Edit/Write yok). Denetçi/araştırmacı ajanlar read-only (+ gerekiyorsa Bash).
- "Raporla, çözme." Karar + uygulama ana döngüde kalır → kontrol kullanıcıda.

## 6. Sub-agent Prompt Disiplini

```
Görev: <net, tek paragraf>
Scope: <dosya listesi / modül>
YAPMAYACAKLARIN: Scope dışı dokunma. Fark ettiğin sorunu raporla, çözme.
Done tanımı: <ne dönünce bitmiş sayılır>
Raporla: <istenen çıktı format>
```

## 7. Sabit Yük (ölçülü — varsayma, ölç)

Her spawn iş başlamadan **sabit yük** öder: araç şemaları + ajan istemi + proje talimatları (CLAUDE.md).
- `general-purpose` ve `tools:` listesi olmayan ajan tüm araç/Skill/MCP şemalarını alır; `tools:` listeli tipli ajan almaz.
- NexusFlow #272: `general-purpose` ≈65k, `tools:` listeli tipli ≈12k (spawn başına ≈−53k). BT-FIKRI geçmişi `general-purpose` için tutarlı (687 spawn, medyan ≈62k). **Tipli ajanın yükü projeye göre ≈10k–110k:** reporthub'da tipli ajanlar (76–109k) `general-purpose` (103k) kadar ağır; neden doğrulanmadı (olası: proje talimatları).
- Kural: tipli ajan tanımında `tools:` listesi zorunlu. Sabit yükü `python <merkez>/tools/token-olcum/token_usage.py fixed-load --match <proje>` ile ölç; "tipli = ≈12k" varsayma.
- Küçük arama/okuma işinde sabit yük işin kendisinden büyük olabilir: ana oturumda doğrudan yap.

## İlişkili
- `tools/token-olcum/README.md` — ölçüm aracı (sabit yük, kol karşılaştırma).
- `.claude/rules/session-memory.md` — sub-agent prompt disiplini.
- Proje agent'ları: `.claude/agents/*.md`.
