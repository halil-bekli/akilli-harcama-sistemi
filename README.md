# Yapay Zeka (OCR) Destekli Akıllı Harcama ve Fiş Yönetim Sistemi

Bu proje, fiş veya fatura görsellerinden OCR kullanarak harcama bilgilerini
otomatik çıkaran, bilgileri SQLite veritabanında saklayan ve Streamlit
üzerinden raporlayan bir Python uygulamasıdır.

## Proje kapsamı

- Kullanıcı fiş/fatura görseli yükler.
- OCR katmanı görseldeki metni okur.
- Ayrıştırma katmanı tarih, toplam tutar ve kategori bilgisini çıkarır.
- Sistem bilgileri SQLite veritabanına kaydeder.
- Streamlit arayüzü kayıtları ve harcama grafiklerini gösterir.
- Tarih, tutar veya kategori için manuel veri giriş formu bulunmaz.

## Dört sprintlik Agile plan

### Sprint 1 - Analiz ve temel proje yapısı

- Gereksinimleri ve kullanıcı senaryolarını netleştirme
- Katmanlı mimariyi belirleme
- Proje klasör yapısını oluşturma
- Git deposunu ve `.gitignore` dosyasını hazırlama

**Kabul ölçütü:** Proje iskeleti açılabiliyor ve katmanların sorumlulukları
belgelenmiş durumda.

### Sprint 2 - OCR ve veri katmanı

- Tesseract/Pytesseract ile görselden metin okuma
- Tarih ve toplam tutar ayrıştırma
- Kategori belirleme kuralının uygulanması
- SQLite şeması ve kayıt işlemleri

**Kabul ölçütü:** Örnek bir fiş görselinden çıkarılan veriler SQLite'a
kaydedilebiliyor.

### Sprint 3 - Streamlit arayüzü

- Fiş yükleme ekranı
- OCR sonucunun kullanıcıya gösterilmesi
- Otomatik kayıt akışı
- Harcama listesi ve temel grafikler

**Kabul ölçütü:** Kullanıcı yalnızca görsel yükleyerek yeni bir harcama
kaydını oluşturabiliyor.

### Sprint 4 - Doğrulama ve teslim

- OCR ayrıştırma birim testleri
- SQLite repository birim testleri
- Hata mesajları ve geçersiz görsel kontrolleri
- Kullanıcı kabul testi ve proje dokümantasyonu

**Kabul ölçütü:** Testler başarılı ve uygulama ders sunumunda çalıştırılabilir
durumda.

## Mimari

Uygulama basit bir katmanlı mimari kullanır:

```text
Streamlit UI
    |
Service Layer
    |
OCR / Parser Layer
    |
Repository / Data Access Layer
    |
SQLite
```

- `app.py`: Uygulama giriş noktası ve Streamlit ekranı
- `src/ocr`: Görselden metin okuma ve alan ayrıştırma
- `src/services`: Uygulama iş akışları
- `src/database`: SQLite bağlantısı ve kayıt sorguları
- `src/models`: Harcama veri modelleri
- `src/config`: Uygulama ayarları
- `tests`: Birim testleri

## Geliştirme sırası

1. Proje iskeleti ve Git kurulumu
2. OCR prototipi
3. SQLite veri katmanı
4. OCR-servis-veritabanı entegrasyonu
5. Streamlit arayüzü
6. Testler ve son düzenlemeler

## Sprint 2 çalışma notları

OCR için Python tarafında `pytesseract` ve görüntü açmak için Pillow kullanılır.
`pytesseract` yalnızca Python aracıdır; bilgisayarda Tesseract OCR motorunun da
kurulu olması gerekir. Türkçe fişler için Tesseract'ın `tur` dil veri dosyası
kurulmalıdır.

Bağımlılıkları proje klasöründe şu komutla kurabilirsiniz:

```powershell
python -m pip install -r requirements.txt
```

Sprint 2 bileşenleri:

- `src/ocr/reader.py`: Görsel dosyasını Tesseract'a gönderir.
- `src/ocr/parser.py`: Tarih, toplam tutar ve anahtar kelime tabanlı kategori çıkarır.
- `src/database/connection.py`: SQLite veritabanını ve `expenses` tablosunu oluşturur.
- `src/database/repository.py`: OCR sonucu oluşan harcama kayıtlarını ekler ve listeler.
- `src/services/expense_service.py`: OCR, ayrıştırma ve veritabanı kayıt akışını birleştirir.
- `run.py`: Sprint 2 için komut satırından çalıştırılabilir giriş noktasıdır.

### Sprint 2'yi çalıştırma

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py "uploads\ornek-fis.jpg"
```

`python run.py` komutu görsel verilmeden de çalışır; veritabanını oluşturur ve
sonraki kullanım için komut örneğini gösterir. OCR ile kayıt oluşturmak için
son komutta kendi fiş görselinizin yolunu kullanın.

Komut; görseli OCR ile okur, tarih/tutar/kategori alanlarını çıkarır ve
`data/expenses.sqlite` dosyasına kaydeder. Tesseract OCR ve `tur` dil verisi
kurulu olmalıdır. Kurulum yolu standart Windows yolu değilse
`src/config/settings.py` içindeki `TESSERACT_COMMAND` değeri güncellenebilir.

## Sprint 3 - Streamlit arayüzü

Arayüzü proje klasöründeyken başlatın:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Tarayıcıda açılan sayfadan yalnızca fiş/fatura görseli yüklenir; tarih, tutar
ve kategori elle girilmez. **Fişi oku ve kaydet** düğmesi OCR işlemini başlatır.
Başarılı OCR sonucu SQLite'a kaydedilir ve sayfada görüntülenir. Kayıtlar
özet metrikler, kategori/ay grafikleri ve fiş listesi halinde gösterilir.

## Sprint 4 - Test, kabul ve teslim

### Temiz Windows kurulumu

1. Python 3.12 ve Tesseract OCR kurun. Windows'ta `winget` ile:

   ```powershell
   winget install --id Python.Python.3.12 --exact
   winget install --id tesseract-ocr.tesseract --exact
   ```

   Türkçe fişler için Tesseract `tur` dil verisi gerekir; İngilizce dil paketi
   (`eng`) de kullanılabilir. Kurulumda `tur` bulunmuyorsa Tesseract'ın Türkçe
   dil verisini yükleyin.
2. Depoyu klonlayıp proje klasörüne geçin:

   ```powershell
   git clone https://github.com/halil-bekli/akilli-harcama-sistemi.git
   cd akilli-harcama-sistemi
   ```

3. Sanal ortamı ve Python bağımlılıklarını kurun:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

4. Uygulamayı başlatın:

   ```powershell
   python -m streamlit run app.py
   ```

   Tarayıcıda Streamlit'in gösterdiği yerel adresi açın (varsayılan:
   `http://localhost:8501`).

Kurulum sonrasında Tesseract `PATH` içinde değilse
`src/config/settings.py` içindeki `TESSERACT_COMMAND` değerini kurulum
yolunuza göre ayarlayın.

### Otomatik testler

```powershell
python -m pytest -q
```

Testler tarih/tutar ayrıştırmayı, eksik veya hatalı fiş metnini, OCR görsel
hatalarını, servis-veritabanı akışını ve Streamlit yükleme/sonuç ekranını
kontrol eder. Aynı testler GitHub Actions üzerinde `main` dalına push ve pull
request açıldığında da çalışır.

### Kaynak dağıtım paketi

Proje kök klasöründe şu komut temiz bir kaynak ZIP'i oluşturur:

```powershell
python scripts/build_release.py 1.0.0
```

Paket `dist/akilli-harcama-sistemi-v1.0.0.zip` konumuna yazılır; sanal ortam,
yerel veritabanı ve yüklenmiş fiş görselleri pakete dahil edilmez. Paketi
GitHub'da **Releases > Draft a new release** ekranından ekleyebilirsiniz:

1. Tag olarak `v1.0.0` yazıp `main` dalından oluşturun.
2. Başlık olarak `v1.0.0 - İlk kullanılabilir sürüm` girin.
3. Otomatik oluşturulan kaynak kod arşivlerine ek olarak yukarıdaki ZIP'i
   release varlığı olarak yükleyin.
4. `Publish release` ile yayımlayın.

ZIP'i açan kullanıcı, `README.md` içindeki temiz Windows kurulumu adımlarını
izleyerek uygulamayı çalıştırabilir.

### Kullanıcı kabul kontrol listesi

- [ ] Uygulama tarayıcıda açılır ve manuel tarih/tutar/kategori formu göstermez.
- [ ] JPG/PNG fiş yüklenebilir; yükleme önizlemesi görünür.
- [ ] **Fişi oku ve kaydet** OCR'ı çalıştırır ve çıkarılan alanları gösterir.
- [ ] Tarih, toplam tutar ve kategori SQLite'a kaydedilir.
- [ ] Başarısız OCR veya geçersiz görsel kullanıcıya hata mesajı verir.
- [ ] Kayıtlar özet metriklerde, kategori/ay grafiklerinde ve tabloda görünür.
- [ ] `python -m pytest -q` başarılı tamamlanır.

### Bilinen sınırlamalar

- OCR doğruluğu fiş görselinin netliğine, yönüne ve baskı kalitesine bağlıdır.
- Kategori, OCR metnindeki anahtar kelimelerle tahmin edilir; eşleşme yoksa
  `Diğer` atanır.
- Alanlar otomatik çıkarılır; belirsiz veya okunamayan bir fiş için uygulama
  hata verir. Henüz OCR sonucunu elle düzeltme işlevi yoktur.
- Veritabanı yerel `data/expenses.sqlite` dosyasında saklanır; yedekleme
 kullanıcı sorumluluğundadır.
