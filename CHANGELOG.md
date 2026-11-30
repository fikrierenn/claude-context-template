# Changelog

Bicim: [Keep a Changelog](https://keepachangelog.com) · Surumleme: [SemVer](https://semver.org)

## [1.10.0] - 2026-12-01

### Eklendi (NexusFlow #272 token ekonomisi — yalnız ÖLÇÜLMÜŞ iyileştirmeler, taze alt-ajan + gerçek token sayısı)
- **`tools/token-olcum/token_usage.py`** (+ `test_token_usage.py`, `ornek-sorular.json`, `README.md`): alt-ajan dökümlerinden
  (`~/.claude/projects/<proje>/<oturum>/subagents/agent-*.jsonl`) araç çağrısı · sabit yük · bağlam büyümesi · toplam işlenen · süre ·
  doğruluk. Yalnız stdlib, yalnız okur. Kaynak: NexusFlow `scripts/token_usage.py` (#279), NexusFlow yolu/kimliği ayıklandı, test geçti.
  **Kullanım** (SANAL-FIKRI dahil, merkez klonundan): `python <merkez>/tools/token-olcum/token_usage.py fixed-load [--match <proje>]`
  (geçmişten ajan türü başına sabit yük, token harcamaz) · `… prompts --questions Q.json --arm ARM` · `… report --questions Q.json --dir <oturum>/subagents`.
  Test: `python <merkez>/tools/token-olcum/test_token_usage.py`. `report` yapılandırılmış (soru × kol) çiftlerinden biri eksikse TOPLAM basmaz, çıkış 2 verir.
- **`_universal/agent-usage.md` §7 "Sabit Yük"** + §1 düzeltmesi: tipli ajan çağır, `tools:` listesi zorunlu, sabit yükü ölç, küçük işi ana oturumda yap.
  Yeni dosya açılmadı (her evrensel satır her oturumda token öder; bootstrap'in `UNIVERSAL_FILES` listesi de değişmedi).
- **`stacks/dotnet-mvc/csharp-roslyn.md`**: C# çağıran/başvuru/tanım sorusu → ana oturumda tek Roslyn çağrısı, ajan açma (ölçüm: ≈0,25k token; alt-ajanda kazanç ölçülemedi, kurala yazılmadı).
- **`bootstrap.ps1` `-Stack postgresql` kabul eder** (ValidateSet + yardım metni; CLAUDE.md şablon bloğu olmayan yığın `none` bloğuna düşer); `bootstrap.sh` yardım metni güncellendi.
- **`stacks/postgresql/postgresql-katalog.md`** (yeni yığın): şema/bağımlılık sorusu → yerel veritabanı kataloğu salt okuma, Grep değil
  (ölçüm: araç çağrısı 23→4, işlenen −%52, doğruluk aynı; n=1, tek proje).

### Ölçüm (BT-FIKRI geçmişi, 01.12.2026, `fixed-load`, 2.905 döküm) — NexusFlow bulgusunu DARALTTI
- `general-purpose` sabit yükü her projede yüksek (spawn medyanı ≈62k, n=687): NexusFlow'un ≈65k bulgusu tutuyor.
- **"Tipli ajan ≈12k" evrensel DEĞİL.** NexusFlow/araclar'da 10–12k; reporthub'da `code-explorer` 76k, `code-reviewer` 106k,
  `security-reviewer` 109k (aynı projede `general-purpose` 103k); duaasistan'da tipli ≈ `general-purpose` (38k). Bu yüzden kural
  "tipli = ≈12k" demez, "ölç" der. Neden doğrulanmadı (olası: proje talimatları); ayrı ölçüm işi.
- `Explore` medyanı 29k (n=42): NexusFlow'daki "Explore ≈65k" ifadesi buraya alınmadı.
- Şablonun 29 ajanından 12'sinde `tools:` listesi yok (api-auth-auditor, bundle-guardian, code-optimizer*, code-reviewer, code-simplifier,
  comment-analyzer, nextjs-component-reviewer, pr-test-analyzer, security-reviewer, silent-failure-hunter, type-design-analyzer):
  listesiz ajan tüm araçları alır. Düzeltme ÖLÇÜLMEDİ → bu sürümde ajan tanımlarına dokunulmadı (issue).

### Alınmadı (ölçüm sonucu, bilerek)
- **Python pyright ve TypeScript language-server (LSP) kuralları EKLENMEDİ**: ölçümde Grep'e yenildi (NexusFlow #281). Şablonda "LSP kullan" yönergesi yazılmaz.
- Kod haritası (eşit bağlam büyümesi), `verify.sh`/`CLAUDE.md` düzenlemeleri: NexusFlow'a özgü.

### Mevcut projeler bunu nasıl alır (kurulum mekanizması VAR; iki sınırı doğrulandı)
- **Evrensel kural (`agent-usage.md`)**: referans kipli projede merkezden okunur → merkez klonu güncellenince (esitle ile ya da `git pull`)
  hemen geçerli, proje tarafında iş yok. `--copy` kipli projede `bootstrap --update` gerekir.
- **Stack kuralları**: proje CLAUDE.md'sinin merkez bloğu stack dosyalarını ADIYLA listeler ve liste bootstrap anında üretilir; var olan
  dosyanın değişmesi anında geçer, **YENİ dosya (`csharp-roslyn.md`) yalnız `--update` ile listeye girer**:
  `bash <merkez>/bin/bootstrap.sh --path <proje> --stack dotnet-mvc --update` (PowerShell: `bootstrap.ps1 -ProjectPath <proje> -Stack dotnet-mvc -Update`).
- **Boşluk 1 — tek yığın:** `--stack` tek değerlidir. `--update --stack postgresql` listeyi YALNIZ postgresql dosyasıyla değiştirir
  (temp projede doğrulandı: `csharp-*` listeden düştü). .NET + PostgreSQL bir proje (NexusFlow) iki yığını birlikte alamaz; geçici çözüm:
  `postgresql-katalog.md`'nin merkez yolunu proje CLAUDE.md'sinde merkez bloğunun DIŞINA elle yazmak. Kalıcı çözüm (`--stack a,b`) bu sürümde yok → issue.
- **Boşluk 2 — `--update` yığını hatırlamaz (mevcut hata, bu sürümle gelmedi):** `--stack` verilmezse `Stack: none` sayılır ve merkez bloğundan
  stack dosyaları SESSİZCE silinir (temp projede doğrulandı). `bin/update-all.sh` `--stack` geçirmeden çağırdığı için `projects.txt` projelerinde
  (BkmArgus, Operax, reporthub) toplu güncelleme stack kurallarını düşürür. O yüzden yığınlı projeler tek tek `--stack` ile güncellenir → issue.

## [1.9.3] - 2026-09-25

### Düzeltildi (Solum ölçümü — kabuk dize lexer'ı)
- **Kabuk (.sh/.bash) dize soyutlaması regex'ten DURUM MAKİNESİNE geçti.** `X="$(python -c '…çok satır…' "$a")"` deseninde
  çift tırnak içindeki `$( … )` komut yerine koyması ve onun içindeki tek tırnaklı çok satırlı program, düz regex'te dıştaki
  çift tırnağı programın ilk `"`ünde kapatıyor ve tırnak eşliği kayıyordu: dize yorum sanılıyor (yanlış pozitif — Solum
  `pre-edit-advisor-gate.sh:142` echo dizesi) ya da yorum dize sanılıyor (GERÇEK ihlal gizlenir). Yeni çözümleyici: `'…'`
  (kaçış yok) · `"…"` (ters bölü kaçışı; içindeki `$( … )` kod, iç içe tırnak taşır) · `$(`/`)` sayacı · `#` yorum yalnız
  kod modunda ve sözcük başında · heredoc (`<<EOF`, `<<-EOF`, `<<'EOF'`, `<<"EOF"`) gövdesi dize. Sabotaj: Solum'un gerçek
  betiğinde yalnız yorum cetvelleri (2/21/23/67) kırık, 142 temiz; gömülü programdan SONRAKİ yorumda Türkçe → KIRIK; heredoc
  gövdesi geçer, sonrası yorum KIRIK.

### Eklendi (Solum tasarım isteği — iki hasar sınıfı tek kapıda)
- **`"karakter"` LİSTE olabilir**: `["turkce", "cp1254_disi"]` — Türkçe harf (UTF-8↔cp1254 uyumsuzluğu) ve konsolda çöken
  karakterler (`─ ⚠ → emoji BOM`) birlikte. Bulgu etiketi ihlal edilen seviyeleri yazar (`kodlama[cp1254_disi+turkce]`).
- **Muafiyet seviye başına**: `{"yol": "SolumUiText.cs", "icerir": "internal const string", "seviye": ["turkce"]}` —
  Türkçe harf affedilir, kutu çizgisi yine KIRIK; "gerekçesiz muafiyet" seviye başına ölçülür ("dosyada 'cp1254_disi' yok").
  `seviye` yoksa tüm seviyeler. Tek dize hâlâ geçerli; geçersiz liste üyesi → KOŞAMADI.
- Sabotaj 11 vaka; bkm-magaza `--hepsi` etkilenmedi (65 dosya). Solum NamingTests'in iki testi artık silinebilir (koşul: GitHub 6. adım YEŞIL).

## [1.9.2] - 2026-09-24

### Eklendi (Solum altıncı fark — paralel koşumda ölçüldü, 8/8 eşdeğerlikten sonra tools/hooks kapsamında 3 dosya ayrıştı)
- **`"kodlama": {"dize_atla": [".py", ".sh", ".ps1", ".psm1"]}`** (varsayılan bu liste): betiğin ÇIKTISI onun arayüzüdür —
  `print("Başarılı")`, üretilen Markdown başlığı — Türkçe olmalı. Bu uzantılarda DİZE içeriği kodlama taramasından çıkarılır,
  YORUM taranır (Solum NamingTests `StripStringLiterals` ile aynı politika). Dosya muafiyeti yorumu da affederdi; NamingTests'ten
  gevşek bir kapı doğardı — o yüzden dize politikası, muafiyet değil. Derlenen dillerde (.cs) dize taranır: arayüz metni ayrı
  sabit dosyasındadır (muaf + `icerir`). Kapatmak: `"dize_atla": []`. Tek geçişli soyutlama (1.8.2 dersi): yorum içindeki tırnak
  dize başlatmaz, dize içindeki `#` yorum başlatmaz. `.sh`/`.bash` için asgari profil eklendi (adlandırma kapısında .sh yok).
- Sabotaj (9 vaka): .py dizede Türkçe → geçer · yorumda → KIRIK · `# it's 'başarılı'` → KIRIK · `print("#başarılı")` → geçer ·
  .sh echo dizesi geçer, yorumu KIRIK · .cs dizesi KIRIK · `dize_atla: []` → dizeler KIRIK · Solum'un gerçek 18 betiği
  (tools/*.py + hooks/*.sh kopyası) varsayılanla 0 bulgu, kapalıyken tam Solum ölçümü (icindekiler 27 · kapi-sina 1 · olcum 2) ·
  bkm-magaza --hepsi etkilenmedi.

### Uyarı (Solum tespiti)
- **Ölü sözcük yalnız süpürme kipinde koşar.** Kanca dosya kipi onu çağırmaz (nüfus tam olmalı). "Açık" görünür ama hiçbir
  şey süpürmeyi otomatik koşturmuyorsa çalışmaz: CI'ya `python …/turkce_tanimlayici_denetimi.py` süpürme adımı koy
  (Solum `tools/ci.py` 6. adım). bkm-magaza: `turkish_baseline.py --map` günlük süpürme bu rolü görür; CI adımı ayrıca değerlendirilecek.

## [1.9.1] - 2026-09-24

### Değişti (Solum çekinceleri — ölçümlü, GMY: "çekincelerini aktar, bu özellikleri de alsın geliştirsin")
- **Kodlama ekseni üç SEVİYE oldu** — `"kodlama": {"karakter": "turkce" | "cp1254_disi" | "ascii"}`. 1.9.0'ın tek boolean'ı
  (`ascii_kaynak`) Solum `src/`'de 209/209 dosyayı kırardı; Solum NamingTests ise 12 Türkçe harfe bakar ve sıfır bulur —
  eşdeğer değildi. Ölçüm iki ayrı hasar sınıfı gösterdi: Türkçe harfler cp1254'te VAR ama UTF-8↔cp1254 uyumsuzluğunda
  `Ba�ar�s�z` olur (`turkce` seviyesi = NamingTests birebir); `─ ⚠ → emoji BOM` cp1254'te YOK, konsola yazılınca
  `UnicodeEncodeError` ile ÇÖKER (`cp1254_disi` seviyesi — NamingTests bunu görmezdi). `ascii` ikisinin birleşimi + fazlası.
  `"ascii_kaynak": true` geriye uyumlu (= `ascii`). Geçersiz seviye → KOŞAMADI (2).
- **Kodlamanın kendi kapsamı/uzantıları**: `"kodlama": {"kapsam": [...], "uzantilar": [...]}`; yoksa adlandırma kapsamı.
  İki eksen iki ayrı soru sorar — Solum adlandırmayı yalnız `src/`'de tutar (tools/ 240 Türkçe tanımlayıcı borcu), kodlamayı
  `tests/ tools/ .claude/hooks` a da yaymak ister. Kodlama bulguları adlandırma döngüsünden AYRILDI: kendi dosya kümesi, taban
  (çırçır) yok, sıfır tolerans, `[kodlama:<seviye>]` etiketiyle basılır; özet satırı `kodlama[x] · N dosya · muaf M · bulgu B`.
  Kodlama kapsamı boş → KOŞAMADI. Argüman kipinde (kanca) kodlama kapsamı dışındaki dosya denetlenmez.
- **Muafiyet**: yol YA DA yalnız dosya adı (alt dizinler aranır; NamingTests biçimi); isteğe bağlı içerik işareti
  `{"yol": "SolumUiText.cs", "icerir": "internal const string"}` — muafiyet "bu gerçekten ekran metni sabitleri dosyası"
  iddiasıdır, işaret dosyada yoksa KIRIK (iş mantığı dosyasına Türkçe yorum yazıp listeye koyma kaçışı kapanır).
- Bulgu metni aykırı karakterleri sayar: `─ U+2500×12 → U+2192×3` (ilk 5).
- Sabotaj (13 vaka): turkce yalnız Türkçe harfli dosyayı kırar, `— ─ →` geçer · cp1254_disi `─ →` kırar, `—` ve Türkçe geçer ·
  ascii_kaynak:true ikisini de kırar · geçersiz seviye KOŞAMADI · ayrı kapsamda tools/x.py yalnız kodlamada kırık ·
  boş kodlama kapsamı KOŞAMADI · dosya adı + doğru icerir geçer · yanlış icerir KIRIK · gerekçesiz muaf KIRIK · yok dosya KIRIK ·
  kanca kipi kapsam dışı dosyayı atlar, kapsam içini kırar · bkm-magaza --hepsi etkilenmedi.
- Taşınmayan: NamingTests `PublicAPI.*.txt` taraması (analizöre özgü). Solum artık `karakter: "turkce"` ile paralel koşup
  NamingTests'in iki testini silebilir.

## [1.9.0] - 2026-09-24

### Eklendi (Solum isteği — GMY: "NamingTests'i genel araca aktar, tüm repolar yararlansın")
- **Ölü sözcük kapısı** (`"olu_sozcuk"`, varsayılan AÇIK): tüketicinin `kod-sozcukleri.ek.txt` listesinde olup taranan kodda
  hiç geçmeyen sözcük süpürme kipinde KIRIK. Ek liste hak edilmiştir; eklendiği kod silinince satır "hiçbir şeyi savunmayan
  muafiyet" olur. Çekirdek sözlüğe UYGULANMAZ (önceden dolduruldu; Solum ölçümü 3.076 sözcük · 910 kullanılmayan = hazırda).
- **Kodlama ekseni** (`"kodlama": {"ascii_kaynak": true, "muaf": [...]}`, varsayılan KAPALI): kaynak dosyada yorum dahil ASCII dışı
  karakter KIRIK — adlandırma değil KODLAMA GÜVENLİĞİ kuralı (dosya kodlaması/konsol/araç zincirinde sessiz bozulma). Muafiyet
  BEYANLI ve DOĞRULANMIŞ: muaf dosya yoksa ya da ASCII dışı karakter taşımıyorsa KIRIK. `naming-conventions.md` §18 (yorum/UI
  Türkçe) DEĞİŞMEZ — Solum `kutuphane-disiplini.md` §6 ile çelişki, iki ayrı eksen olarak çözüldü; açan depo korunur, açmayan etkilenmez.
- Sabotaj: ölü sözcük → KIRIK · Türkçe yorum (kodlama açık) → KIRIK · doğru muaf → geçer · gerekçesiz muaf → KIRIK · yok muaf → KIRIK.
- Taşınmayan: Solum `NamingTests`'in `PublicAPI.*.txt` taraması — o analizöre özgü, merkezde ölü kod olurdu.

## [1.8.2] - 2026-09-24

### Düzeltildi
- Yorum ve dize soyutlaması artık TEK geçişte (soldan sağa alternasyon). Önce yorum sonra dize sırası, `"http://localhost"`
  içindeki `//`yi yorum sanıyor, tırnak eşleşmesini kaydırıyor ve dosyanın ilerisindeki Türkçe UI dizesini "tanımlayıcı"
  diye yakalıyordu (bkm-magaza `CorsGateTests`, iki URL dizesi). Aynı sınıf `#` (.py/.ps1) ve `--` (.sql) için de düzeldi.
  Sabotaj: URL dizesinden sonra `var ölçü` → yakalanır; Türkçe UI dizesi → geçer.
- `alan_adlari`/`sozlesme_adlari` kara liste katmanında da SÖZCÜK düzeyinde, küçük harf (ak liste katmanıyla aynı kural).
  Önce tam tanımlayıcı isteniyordu: `IX_SolumSetting_Kapsam` için "Kapsam" yetmiyor, tam ad da gerekiyordu (Solum ölçtü).
- Süpürme kipi yalnız DOSYALARI açar (`is_file`): `Solum.Sql` gibi uzantıya benzer dizin adları PermissionError ile çökertiyordu.
- `VERSION` 1.8.2 (bayat 1.8.1 kalmıştı — tüketici sürümü buradan okur).
- Sözlük: İngilizce şema/tel sözleşmesi sözcükleri (loaded, candidates, floor, shelved, expires, seen, issued, used…).
- `naming-conventions.md` 19. kural: evrensel katmandaki `Solum` örneği kaldırıldı (bin/durum.sh merkez sağlığı).

## [1.8.1] - 2026-09-24

### Eklendi
- Ayar `"sozlesme_adlari": [...]` — istemciye/DB'ye görünen Türkçe SÖZLEŞME adları (JSON alanı, kolon, rota parçası)
  kapıdan BORÇ olarak geçer; alan adından ayrı: süpürme özeti sayısını basar, sözleşme İngilizceye geçince satır
  silinir ve kapı eski adı yeniden yakalar. bkm-magaza: ön yüz tamamen çevrildikten sonra kalan bulguların çoğu
  `stokAdi`/`mailDurum`/`kullaniciAdi` gibi tel adlarıydı — tanımlayıcı değil.
- Sözlük: ön yüz bileşen turunun İngilizce sözcükleri (muted, heading, freshness, suggestion, velocity, …).

## [1.8.0] - 2026-09-24

ADLANDIRMA STANDARDININ İKİ "NİYET" SATIRI KAPIYA BAĞLANDI.

naming-conventions.md §5 zorlama tablosunda §2 (biçim) ve §3 (bileşen) "YOK — yazılacak" duruyordu.

### Eklendi (opt-in — varsayılan kapalı, mevcut tüketiciler kırılmaz)
- `"bicim": true` — bildirilen adın dile göre biçimi: C# PascalCase (özel alan `_camel`), Python snake/UPPER/Pascal(sınıf),
  JS camel/Pascal/UPPER, PowerShell `Verb-Noun` + Pascal/camel, SQL Pascal (+ PK_/IX_/FK_ kısıt önekleri).
- `"bilesen": {"onekler": [...]}` — CSS/DOM bileşen adları: `.css` seçicileri, `.html` class/id/for, `.js/.mjs` içindeki
  class/id DİZELERİ (el(), $('#'), classList, querySelector, getElementById, className, class="…"). Kurallar: kebab-case,
  ilk parça tip öneki (varsayılan küme `btn form view field tab card badge alert list table row cell chip filter modal
  overlay toast nav header footer section panel menu icon label input select text link img grid col page app`) ya da
  durum `is-/has-`, `-btn/-dugme/-buton` soneki yasak, parçalar ak listede. Hex renk ve CSS sözde sınıfları atlanır.
- `.css/.html` dosyaları argüman kipinde hedef olabilir; yalnız bileşen katmanıyla taranır.

### Ölçüm (bkm-magaza, iki katman açık)
- Biçim: tüm kodda **0** bulgu (kod zaten biçime uygun; sentetik sabotaj: `getCount`/`BAD_NAME` C#, `LoadData`/`data_reader` Python yakalandı).
- Bileşen: styles.css 111 · index.html 27 · app.js 85 → harita 1145 → **1328 bulgu / 44 dosya**; `guncelle-btn` (sonek), `btnDevice` (kebab değil), `filtre-alan` (önek + ak liste), `update_button` yakalandı; `btn-scan`, `btn-primary`, `is-active`, `#view-search` geçti; hex renk `#a69d91` atlandı.
- Kapalıyken regresyon: sayılar 1.7.2 ile aynı.

## [1.7.2] - 2026-09-24

TEST ADI KURALIN DIŞINDA — ÖLÇÜLDÜ.

Solum kapıyı süpürdü: 381 dosya, 4087 bulgu, %78'i (2864) test metodu adı; gerçek üretim yüzeyi %9. Bir test adı
çağrılmaz, tek okunduğu yer koşucu çıktısıdır — insan mesajı. 2864 gürültü bastırma öğretir, bastırma kuralı öldürür.

### Degisti
- `turkce_tanimlayici_denetimi.py`: test özniteliği (`[Fact]/[Theory]/[Test]/[TestMethod]/…`) taşıyan C# metodunun
  ve Python `def test_*` fonksiyonunun ADI taranmaz (nötr yer tutucu), GÖVDESİ ve sınıf adı taranır. Ayar gerekmez;
  sınır niyetten değil ölçülebilir işaretten. bkm-magaza test dosyaları: 175 → (aşağıda ölçüm) bulgu.
- REHBER: "ek ak liste adımı kapıdan ÖNCE" (ürün adı ilk koşumda en sık bulgu olmasın — Solum: `Solum` 61 kez).
- Çekirdek sözlük: `chart board href` (İngilizce; Solum süpürmesinde çıktı).

## [1.7.1] - 2026-09-24

ADLANDIRMA STANDARDI TEK YERDE.

GMY (bkm-magaza): "bileşen isimlendirmesi de standart olmalı — biri btn-okut olurken diğeri guncelle-btn,
birisi guncelle_buton olmamalı; bu tüm isimlendirmeler için geçerli; bu kurallar template tarafında olmalı;
yeni projelerde böyle hatalar olmasın." Ölçüm: bkm-magaza'da 202 bileşen adının 111'i Türkçe, 28'i camelCase
id, buton eki 1 önek / 6 sonek.

### Eklendi
- `templates/.claude/rules/_universal/naming-conventions.md` (19. evrensel kural): dil · dil başına TEK biçim
  (C#/JS/Python/PowerShell/SQL/CSS) · bileşen adı (kebab, TİP ÖNEKİ, değişken ve durum ayrı sınıf) · dosya/dizin/
  rota/JSON/env/git · sözleşme değişimi (çift yaşatma) · argo okunuşlu sözcük yasağı · **zorlama tablosu** —
  hangi satırı hangi kapı tutuyor; "YOK" yazan satır niyettir, kural değil.
- `turkish-ui.md` kod satırı yeni kurala işaret eder.

### Yol haritası (kapı YOK — yazılacak)
- Araca **biçim** profili (dil başına case denetimi) ve **bileşen** profili (.css seçicileri + .html/.js class/id
  dizeleri: kebab + ak liste + önek politikası `bilesen_onekleri`). Gelene kadar §2-§4 gözle.

## [1.7.0] - 2026-09-24

TURKCE TANIMLAYICI KAPISI TUM KODU GORUYOR.

Kapı yalnız .cs/.razor tarıyordu. bkm-magaza ölçtü: bir gecede 9 Türkçe Python fonksiyonu
(`katla`, `sikistir`, `son_ses_duzle`…) ve JS yardımcıları kapıdan sessizce geçti; GMY yakaladı
("yenileri bile Türkçe yaptın"). Kural metni davranışı değiştirmez, kapı değiştirir.

### Eklendi
- `tools/turkce_tanimlayici_denetimi.py`: dil profilleri — `.js/.mjs/.cjs/.ts`, `.py`, `.ps1/.psm1`, `.sql`.
  Her dil için yorum/dize soyutlama (Türkçe yorum ihlal DEĞİL), bildirim desenleri (ak liste yalnız
  bildirilen ada bakar; parametre listeleri bölünür) ve anahtar sözcük kümesi.
- `--tabansiz` bayrağı: taban yok sayılır → "dokunulan dosya tamamen temiz olmalı" kuralı kancadan zorlanır.
- Ayar `"uzantilar"`: süpürmenin taradığı uzantılar. VARSAYILAN ESKİ KÜME (.cs/.cshtml/.razor) —
  yeni diller OPT-IN, mevcut tüketicilerin süpürmesi kırılmaz. Argüman kipi desteklenen her uzantıyı işler.
- Süpürme `node_modules/.git/dist/www` dizinlerini atlar.

### Ölçüm (bkm-magaza, 24.09)
- Eski davranış korunuyor: `.cs` kapsamı 512 → 512 bulgu (aynı).
- `.py` dosyasında Türkçe yorum/dize 0 bulgu; `katla`/`sikistir` fonksiyonları yakalandı.
- `.ps1` `<# #>` başlığı 0 bulgu (ilk denemede 3 yanlış pozitif veriyordu — soyutlama sebebi).

## [1.6.0] - 2026-09-23

ASAMA 2 — KOPYA KIPI VARSAYILAN OLMAKTAN CIKTI.

1.5.0 tek merkezi kurdu ama kapisi yoktu: bugun kurulan yeni bir depo yine 18 kural
kopyasi alir ve dogdugu anda 171'inci sapma adayi olurdu. Bu surum o kapiyi koyuyor.

### Degisti — KIRICI

- **`bootstrap.sh` ve `bootstrap.ps1` varsayilani artik REFERANS.** Kural dosyalari
  KOPYALANMAZ; `CLAUDE.md`'ye hangi kurallarin gecerli oldugunu ADIYLA SAYAN bir
  isaretci blogu yazilir (olculmus referans uygulama `bkm-magaza/CLAUDE.md` deseni:
  yol vermek "bir yerlerde var" der, LISTE vermek "sunlar seni baglar" der).
- **`--copy` / `-Copy` hala var ama GEREKCE ISTER** (`--reason` / `-Reason`).
  Gerekcesiz kopya reddedilir (cikis 1) ve gerekce `CLAUDE.md`'ye islenir — bir yil
  sonra okuyan "bayat mi bilerek mi" diye sormak zorunda kalmasin diye.

### Eklendi

- **`bin/_merkez_blok.py`** — isaretci blogunu CLAUDE.md'ye yazan/tazeleyen yardimci.
  Idempotent (blok varsa DEGISTIRILIR). Ayri dosya olmasinin sebebi olculdu: blok
  metni backtick, tirnak ve Turkce karakter tasiyor ve heredoc'a gomulunce kacis
  katmanlari eriyip kodu bozdu (DEVIR §7 ilk tuzagi).
- **Referans kipinde YEREL kural baglantilari merkeze cevrilir.** Sablonun CLAUDE.md'si
  metin icinde `.claude/rules/session-protocol.md` gibi yerel yollara baglanti veriyor;
  o dosyalar kopyalanmadigi icin baglantilar bosluga giderdi — ve okuyan "kural yok"
  demez, baglantiya TIKLAMAZ ve kurali hic okumaz.
- **`--update` / `-Update` kipinde isaretci TAZELENIR** — bayat bir kural listesi,
  listenin olmamasindan beterdir (okuyan onu guncel sanir).

### Duzeltildi

- **`durum.sh` REFERANS tespiti Asama 2'nin sonucunu GOREMIYORDU.** Desen yalniz
  `../<depo>/.claude/rules` bicimini taniyordu; merkezin kanonik yolunda arada
  `templates/` var. Yani `bootstrap --reference` ile kurulan depo "REFERANS" degil
  "-" gorunurdu: kapinin olctugu sey, olcmesi gereken sey degildi.
- **`python3` bu makinede YOK** (yalniz `python`) ve kod `python3` diyordu — ilgili
  adim SESSIZCE atlaniyordu. Artik komut cozumleniyor (`python3`/`python`/`py`), VE
  referans kipinde blok yazilamazsa kurulum SERT HATA verir (cikis 2). Gerekce:
  o durumda kural dosyasi da yok, isaretci de yok — geriye KURALSIZ ama "kuruldu"
  gorunen bir depo kalir.
- `bootstrap.ps1` artik **UTF-8 BOM'lu** (DEVIR §7 ikinci tuzagi: BOM'suz UTF-8 bir
  Turkce .ps1'i PS 5.1 ANSI okur).
- Bitis ozeti kipe gore dogru konusuyor (eskiden referans kipinde de "15 universal
  kopyalandi" diyordu).

### Sinandi

Yedi kosum, ikisi sabotaj: gerekcesiz `--copy` RET · varsayilan referans (kural
kopyalanmadi, 22 kural adiyla listelendi) · `durum.sh` REFERANS goruyor · `--copy
--reason` kopyaladi ve gerekceyi yazdi · **python yokken referans kipi KOSAMADI(2)
verdi** · PowerShell iki kipte de calisti · baglanti duzeltmesi sonrasi sarkan yerel
kural baglantisi 0.

## [1.5.0] - 2026-09-23

TEK MERKEZ (Asama 1 — `docs/MIMARI-KARARI-2026-09-23.md`). 1.4.0 geri akis yolunu
ekledi ama bir ay sonra yakinsama olmadi: sebep eksik ayak degil, **iki merkez**
olmasiydi. Ekosistemin en olgun kapisi sablonda degil bir TUKETICIDE (`pusula`)
duruyordu; `bkm-magaza` kurallar icin sablonu degil onu isaret ediyordu. Bu surum
o kapiyi merkeze aliyor ve sablonun kendi bayat kurallarini kapatiyor.

Olcum degismedi (39 depo · SAPMA 158 · referans 1) — tuketici deposuna dokunulmadi.
SAPMA'nin dusmesi Asama 3'un isi ve depo basina, kendi oturumunda yapilir.

### Eklendi

- **`tools/turkce_tanimlayici_denetimi.py` + `tools/kod-sozcukleri.txt`** — pusula'dan
  terfi. Uc katmanli kapi: Turkce harf taramasi + ASCII kara liste + AK LISTE.
  Yorumlari ve dizeleri BILEREK taramaz (onlar Turkce olmali).
  - Kok artik CAGIRANIN yerinden bulunur (`.git`/`.claude` yukari arama ya da
    `TURKCE_KAPI_KOK`). ⚠ Terfide duzeltilen en kritik sey: eski `__file__.parent.parent`
    merkeze tasininca kapinin SABLONU taramasina yol acardi — sessizce yesil.
  - Projeye bagli ne varsa tuketiciye tasindi: `.claude/turkce-kapi.json` (kapsam,
    alan adlari), `.claude/kod-sozcukleri.ek.txt` (deponun kendi sozcukleri),
    `.claude/turkce-taban.json` (donmus borc).
  - Alti kosumla sinandi, her biri sabotaj + geri alma ile.
- **`docs/ASAMA-1-TEK-MERKEZ-2026-09-23.md`** — 12 sapmanin tek tek siniflandirmasi
  (bayat mi / bilerek mi), GMY kararlari, Asama 3 recetesi.
- **`harvest.sh` `tools` kategorisi** — kapilar `.claude/` altinda degil depo kokunde
  durur ve harvest onlari HIC gormuyordu; ilk terfi bu yuzden elle yapildi.

### Degisti

- **`_universal/test-discipline.md`** — YAZILI KURAL ≠ UYGULANAN KURAL (on olculmus
  vaka) + davranissal kontrat > snapshot. Sablon bayatti.
- **`_universal/error-handling.md`** — "Reddet mi, Say mi?" dogrulama siniri olcutu
  (celiski→reddet, eksiklik→say) + merkezi hata siniflandirici.
- **`_universal/commit-discipline.md`** — commit → TODO `[x]` ayni anda · kirmizi kip
  geri alirken yasak liste NIYETE bakmaz (`reset --hard` vakasi).
- **`_universal/todo-verification.md`** — yeni madde acmadan once dup-grep.
- **`stacks/dotnet-mvc/csharp-conventions.md`** — `partial class` sifir-risk split +
  Blazor `.razor` code-behind nuansi. (`_universal`'a DEGIL: icerik .NET'e bagli.)
- **`harvest.sh` esigi KALDIRILDI** — "5+ depo → _universal adayi" oneri uretmeyi
  birakti. Olculdu: esigi gecen 8 dosyanin 4'u stack kuralidir; en yaygin dordu
  (9/8/8/7 depo) zaten evrensel degil. Esik, scriptin kendi basligiyla celisiyordu.
- **`_universal/footprint-ladder.md`** — icindeki proje adi sizintisi temizlendi.
- Cekirdek ak listeden 4 proje/alan adi cikarildi (`solum`, `vardiya`, `vrd`, `mizan`) —
  kanonik liste proje adi tasimaz.

### Duzeltildi (ayni gun, tuketici olcumleriyle)

- **`_universal` proje adi tasiyordu** — `work-protocol.md` bes ayri yerde bir
  tuketicinin ajan adlarini (`bkmargus-*`), `footprint-ladder.md` bir baska depoyu
  aniyordu. Temizlendi. Somut zarar: baska bir depo o kurali okuyup VAR OLMAYAN
  ajanlari cagirmaya calisir ve "danistim" sanir.
- **`durum.sh`'a MERKEZ SAGLIGI kapisi** — `_universal`'da proje adi taramasi.
  Sabotajla sinandi. Dar tutuldu (yalniz teknik baglamdaki ad): genis surum `ajan`
  adli depo yuzunden 7 bulgunun 7'sini yanlis pozitif verdi.
- **`durum.sh` artik `diff --strip-trailing-cr`** kullaniyor (`cmp -s` degil).
  ⚠ Olculdu: bugunku 169 sapmanin SIFIRI satir-sonu kaynakli, yani sayi DEGISMIYOR.
  Olcutun dogru olmasi bugun fark yaratmasindan bagimsizdir.
- **Tuketicilere birakilan bildirim dosyalari** (39 depo) ASCII sadelestirilmis Turkce
  iceriyordu — `turkish-ui.md:18` ihlali, ustelik karisik. Duzgun Turkceye cevrildi ve
  ureteci kendi ciktisini sinar hale getirildi.
- **"BAYATLAYAN" etiketi "AYRISMIS"a cevrildi.** Iki tuketici bagimsiz olarak olctu:
  bes dosyanin besinde de IKI YONDE fark var. "Bayat" sanip silmek, yerelde olgunlasan
  kurali ekosistemden sessizce yok eder. Bildirim artik uc kova gosteriyor.

### Bilinen — kapanmadi

- `session-protocol.md` ve `agent-usage.md` iki yonlu sapiyor (her iki tarafta da
  otekinde olmayan olgun icerik var); terfi karari bekliyor.
- Depo adi `Norma` olacak ama **Asama 2'de**, `bootstrap --reference` ile ayni commit'te.
  Adi degistirip davranisi birakmak kozmetiktir.
- `bin/projects.txt` 3 depo iceriyor; `harvest --scan` yalniz onlari tarar, `durum.sh`
  ise 39'unu kesfeder. Iki olcum araci ayni paydayi kullanmiyor.

## [1.4.0] - 2026-08-23

Sablon 11 Haziran'dan 23 Agustos'a kadar **0 commit** aldi. Ayni donemde
projeler .claude/ altina 100'un uzerinde commit atti (pusula 48, Operax 35,
reporthub 28, BkmArgus 6). Sebep mimari degildi — `_universal`/`stacks`/`project`
ayrimi dogruydu, bootstrap calisiyordu. Sebep **geri akis yolunun olmamasiydi**:
iyilestirme isin yapildigi yerde doguyor, merkeze donemiyor, merkez geride
kaliyor, geride kalinca `update` projeleri GERIYE alacagi icin kimse
calistirmiyor. Bu surum o dongunun eksik ayagini ekliyor.

### Eklendi

- **`bin/harvest.sh`** — ters yon. Projelerde olgunlasan yetenegi sablona tasir.
  - `--scan` neyin geride kaldigini listeler (yayginlik + sapma)
  - `--diff <dosya> <proje>` farki gosterir
  - `--promote <dosya> --from <proje> --to <hedef>` terfi ettirir
  - Siniflandirmayi (universal/stack/local) **makine yapmaz**; yayginlik olcer, oneri verir, karari insan verir.
  - `projects.txt` bossa `D:\Dev` altinda `.claude/` olan projeleri otomatik kesfeder.

- **`_universal/evidence-discipline.md`** — olc, dogrula ya da "DOGRULANMADI" de.
  Alt-ajan ciktisi kanit degildir. (Tarama: 8 hedef projenin **hicbirinde** yoktu.)

- **`_universal/work-protocol.md`** — Danis → Yap → Kontrol Ettir → Smoke.
  (8 projeden 7'sinde yoktu.)

- **`_universal/footprint-ladder.md`** — yeni yetenek en dar basamakta.

- **`_universal/skills/cati-degerlendirme`** — dis bir catiyi (ABP, XAF, Orchard,
  Aspire, Clean Architecture sablonlari…) inceleyip ondan ne alinacagina karar
  verme danismani. Kopya olcumu, cati/kutuphane/sablon ayrimi, aktif tuketici
  kosulu, mekanizma-esleme ayrimi, strangler goc modeli.

- **`_universal/skills/surum-disiplini`** — paket surumleme ve degisiklik gunlugu.
  SemVer karari, CHANGELOG bakimi, public API yuzeyi izleme
  (`Microsoft.CodeAnalysis.PublicApiAnalyzers`), sinsi kirici degisiklikler.

- **`hooks/pre-edit-advisor-gate.sh`** — bir alana oturumdaki ILK dokunusu
  **BLOKLAR**, hangi danismana danisilacagini soyler.

- **`hooks/pre-commit-review-gate.sh`** — staged dosyalara gore zorunlu
  denetcileri hesaplar; mesajda `[reviewed: ...]` ya da
  `[review-skipped: <gerekce>]` yoksa commit'i **BLOKLAR**.

### Onemli — hook'lar esleme dosyasi ISTER

Iki hook da **mekanizma**dir; hangi yolun hangi danismana/denetciye gittigi
**projeye ozeldir** ve sync EDILMEZ. Her projede su iki dosya olusturulmali:

```
.claude/advisor-map.conf    alan::desen1,desen2::danisman::gerekce
.claude/review-map.conf     etiket::grep-deseni::gerekce
```

Esleme dosyasi yoksa hook sessizce gecer (bloklamaz). Bu bilincli: yanlis
danismani isaret etmektense hic isaret etmemek yeglenir.

Gerekce olculdu: hook'lar once BkmArgus'un kendi danismanlarini gövdeye gömülü
tasiyordu. Operax'a tasindiginda orada o danismanlar yok — kapi bloklayip **var
olmayan** bir danismani isaret ediyordu.

### Duzeltildi

- **`projects.txt` bostu** — tum satirlar yorumdu, `update-all.sh` hic gercek bir
  projeye yoneltilmemisti. Uc proje ile dolduruldu (hepsi degil; uc proje
  calisirsa genisletilir).

