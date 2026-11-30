---
paths:
  - "**/*.sql"
  - "**/Migrations/**"
---

# PostgreSQL — şema ve bağımlılık soruları: katalog önce

_Ölçüm: NexusFlow #272 anlamsal araçlar (30.11.2026), 3 soru, n=1: Grep/Read'e göre araç çağrısı 23→4, bağlam büyümesi −%33,
işlenen −%52, süre −%22, doğruluk aynı. Tek proje, tek koşu: gürültü ±%10–15; yön tutarlı, büyüklük kesin değil._

Soru "bu tabloya hangi FK / tetikleyici / görünüm / kısıt bağlı", "son şemada X var mı", "bu işlevi hangi tetikleyici çalıştırıyor"
türündeyse migration dosyalarında Grep'le başlama; **yerel geliştirme veritabanının kataloğunu salt okuma sorgula**:

- FK: `pg_constraint` (`contype='f'`, `confrelid = 'şema.tablo'::regclass`)
- Tetikleyici: `pg_trigger` (`NOT tgisinternal`) + `pg_get_triggerdef(oid)` (zamanlama, olay, satır/ifade düzeyi, işlev)
- Nesne bağımlılığı: `pg_depend` + `pg_describe_object(...)`; görünüm/tablo kullanımı: `information_schema.view_table_usage`
- Koruma/politika taraması: `pg_policy`, `pg_trigger.tgfoid`

## Kurallar

1. Yalnız yerel/geliştirme veritabanı, her sorgu salt okuma (yalnız `SELECT`). Paylaşılan ya da üretim veritabanına bağlanma.
2. `regclass`/`regproc`/`regprocedure` sütunlarını `::text`'e çevir (bazı istemciler bu türleri okuyamaz).
3. Çıktıyı sınırla (`LIMIT`, `head -50`); tüm kataloğu dökme.
4. Neden katalog: migration geçmişi son durum değildir (sonraki dosya düşürebilir/değiştirebilir) ve `DO`/`format()` ile döngüde
   kurulan nesneler düz metin aramasında görünmez.
5. Katalog neyi **bilmez**: PL/pgSQL gövdesindeki tablo yazmaları (`pg_proc.prosrc ~* 'insert\s+into\s+x'` ile ara) ve uygulama
   kodundaki ham SQL (Grep). Bunlar için Grep/Read kullan.
6. Veritabanı ayakta değilse (küme kapalı) migration dosyalarını Grep'le oku ve cevaba "katalog doğrulanmadı" yaz; kümeyi yalnız
   projenin yerel geliştirme betiğiyle başlat.
