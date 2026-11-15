# P02 - Smart Recycling Bin (Akıllı Geri Dönüşüm Kutusu)
## Görüntü İşleme ve Yapay Zekâ Sınıflandırma Modülü
**İstanbul Okan Üniversitesi - Mühendislik ve Doğa Bilimleri Fakültesi**  
*Mühendislik Tasarımı Dersi Projesi*

---

## 📌 Proje Genel Bakışı
Bu modül, **Smart Recycling Bin** projesinin **Bilgisayar Mühendisliği** kapsamındaki görüntü işleme, nesne tanıma, atık sınıflandırma ve kullanıcı arayüzü bileşenlerini oluşturur.

Sistem, kameradan alınan atık görüntülerini derin öğrenme tabanlı bilgisayarlı görü algoritmalarıyla analiz ederek atığı 4 ana geri dönüşüm kutusuna ve ayrıştırılamayan atık kategorisine yönlendirir:
1. 🟦 **PAPER (Kağıt)** - Mavi Bölme (Karton, gazete, pizza kutusu, kağıt bardak vb.)
2. 🟨 **PLASTIC (Plastik)** - Sarı Bölme (Pet şişe, kapak, poşet, ambalaj vb.)
3. 🟩 **GLASS (Cam)** - Yeşil Bölme (Cam şişe, kavanoz, bardak vb.)
4. ⬛ **METAL (Metal)** - Gri Bölme (İçecek kutusu, konserve tenekesi, folyo vb.)
5. 🟥 **OTHER (Diğer)** - Geri dönüştürülemeyen / tehlikeli atık haznesi

---

## 🎯 Proje Hedefleri ve Performans Göstergeleri (KPIs)
Proje şartnamesinde belirtilen göstergeler:
* **Sınıflandırma Doğruluğu (Classification Accuracy):** &ge; 90%
* **Ayrıştırma Yanıt Süresi (Sorting Response Time):** &le; 2.0 saniye
* **Atık Ayrıştırma Oranı (Waste Separation Rate):** &ge; 80%
* **Kullanıcı Memnuniyeti:** &ge; 85%

Son model değerlendirmesinde (1.804 ayrılmış test görseli) doğruluk **%74,22**, atık ayrıştırma oranı **%72,07** ve model çıkarım süresi ortalama **12,84 ms** ölçülmüştür. Doğruluk ve ayrıştırma hedefleri henüz karşılanmamıştır. Mekanik süre ve kullanıcı memnuniyeti fiziksel prototip üzerinde ölçülmemiştir. Ayrıntılar `models/classification_report.md` ve `models/metrics.json` dosyalarındadır.

---

## 📊 TACO Veri Seti Entegrasyonu
**TACO (Trash Annotations in Context)** anotasyonları ve indirilen görseller `data\raw\TACO` klasöründen işlenir. Bu çalışma alanında 1.500 fotoğraf indirildi.
- TACO veri setinde yer alan **60 alt kategori**, akıllı kutunun 4 fiziksel bölmesine haritalanmıştır (`src/taco_mapper.py`).
- Çoklu iş parçacığı (multi-threading) destekli indirici (`src/dataset_downloader.py`) ile görüntüler indirilmiş ve hazırlanmıştır.
- YOLO formatında etiketler (`data/processed/yolo_dataset`) ve sınıflandırma kırpıntıları (`data/processed/classification_crops`) otomatik olarak üretilmiştir.

---

## 🏗️ Proje Dizin Yapısı
```
Smart Recycling Bin Image Processing/
├── .venv311/                      # Python 3.11 sanal ortamı
├── data/
│   ├── raw/
│       ├── TACO/                  # TACO annotations and source images (optional)
│       └── classification_images/  # Your labeled photos, one folder per class
│   └── processed/
│       ├── classification_crops/  # Train / Val / Test kırpılmış atık görüntüleri
│       └── yolo_dataset/          # YOLO formatında data.yaml ve bounding box etiketleri
├── models/
│   ├── smart_bin_classifier.pth   # Eğitilmiş MobileNetV3 model ağırlıkları
│   ├── classification_report.md   # Model başarı ve KPI raporu
│   └── metrics.json               # Karmaşıklık matrisi ve metrik verileri
├── src/
│   ├── taco_mapper.py             # 60 TACO sınıfı -> 4 Kutu haritalama mantığı
│   ├── dataset_downloader.py      # Hızlı, kesilmeye dayanıklı görüntü indirici
│   ├── dataset_preparator.py      # Veri seti bölme, YOLO ve Crop üretimi
│   ├── import_trashnet.py         # TrashNet görsellerini sınıf klasörlerine aktarma
│   ├── import_realwaste.py        # RealWaste görsellerini sınıf klasörlerine aktarma
│   ├── prepare_custom_dataset.py  # Kendi fotoğraflarını splitlere ekleme
│   ├── model.py                   # MobileNetV3 hafif derin öğrenme modeli
│   ├── bin_controller.py          # Servo motor ve LED donanım simülatörü
│   ├── evaluate.py                # Doğruluk, F1 ve Karmaşıklık Matrisi metrikleri
│   ├── run_evaluation.py          # Test seti üzerinde tam değerlendirme çalıştırıcı
│   └── inference.py               # Gerçek zamanlı görüntü işleme ve görsel bindirme hattı
├── web_app/
│   ├── app.py                     # Flask web sunucusu ve REST API
│   └── templates/
│       └── index.html             # Dokunmatik ekran LCD simülasyonu & Web Dashboard
├── requirements.txt               # Gerekli kütüphaneler listesi
└── README.md                      # Proje dokümantasyonu
```

---

## 🚀 Hızlı Başlangıç ve Çalıştırma

### 0. Başka bir bilgisayarda kurulum (Windows)
Depoyu klonladıktan sonra Python 3.11 kurulu olduğundan emin olun. Sanal ortamı ve bağımlılıkları proje klasöründe oluşturun:
```powershell
py -3.11 -m venv .venv311
.\.venv311\Scripts\python.exe -m pip install --upgrade pip
.\.venv311\Scripts\python.exe -m pip install -r requirements.txt
```

Ardından aşağıdaki web uygulaması komutunu çalıştırın. `models\smart_bin_classifier.pth` model dosyası depoda bulunmalıdır. Bu dosya varsa uygulama çevrimdışı açılabilir; dosya yoksa MobileNetV3 ön-eğitimli ağırlıklarını indirmek için internet bağlantısı gerekir. Veri setleri ve sanal ortam Git'e eklenmez; eğitim veya test galerisi için veri setlerini ayrıca edinip aşağıda belirtilen konumlara yerleştirin.

### 1. Web Uygulamasını Başlatma (Dokunmatik Ekran & Kullanıcı Arayüzü)
```powershell
.\.venv311\Scripts\python.exe web_app\app.py
```
Tarayıcınızdan **`http://127.0.0.1:5000`** adresine giderek:
- **"Please Place the Waste"** dokunmatik ekranını inceleyebilir,
- Web kamerasını açarak veya dosya yükleyerek anlık sınıflandırma yapabilir,
- TACO test galerisinden tek tıkla test yapabilir,
- İlgili bölmenin servo kapağının açılış animasyonunu ve donanım sinyallerini izleyebilirsiniz.

### 2. TACO Veri Setinden Daha Fazla Görüntü İndirme
TACO anotasyon dosyasını `data\raw\TACO\annotations.json` konumuna kopyalayın. Fotoğrafları proje klasöründeki aynı TACO klasörüne indirin:
```powershell
New-Item -ItemType Directory -Force data\raw\TACO
Copy-Item "$env:USERPROFILE\OneDrive\Masaüstü\TACO-master\data\annotations.json" data\raw\TACO\annotations.json
.\.venv311\Scripts\python.exe src\dataset_downloader.py --annotations data\raw\TACO\annotations.json --output_dir data\raw\TACO --workers 8
```

### 3. Veri Setini Hazırlama (YOLO & Kırpıntılar)
```powershell
.\.venv311\Scripts\python.exe src\dataset_preparator.py
```

### 4. Kendi Fotoğraflarınızı Veri Setine Ekleme
Her fotoğrafta mümkünse tek bir atık nesnesi bulunsun. Nesneyi doğru sınıfa koyun; farklı nesneler, açılar, arka planlar ve ışık koşulları kullanın. Aynı nesnenin benzer fotoğraflarını birden fazla sınıfa koymayın.

Fotoğrafları aşağıdaki klasörlere ekleyin:
```text
data\raw\classification_images\PAPER
data\raw\classification_images\PLASTIC
data\raw\classification_images\GLASS
data\raw\classification_images\METAL
data\raw\classification_images\OTHER
```

Her sınıf için başlangıç hedefi en az 300 farklı fotoğraftır. Betik her sınıfı yaklaşık %70 eğitim, %15 doğrulama ve %15 test olarak böler. Aynı görüntü dosyası yalnızca bir kez kullanılır. Üretilen `custom_` dosyaları yeniden çalıştırmada güncellenir; diğer veri dosyaları korunur.

```powershell
.\.venv311\Scripts\python.exe src\prepare_custom_dataset.py
```

### 5. TrashNet Veri Setini Ekleme
Proje klasörünün yanındaki `trashnet-master\data\dataset-resized.zip` arşivi `PAPER`, `PLASTIC`, `GLASS`, `METAL` ve `OTHER` sınıflarına aktarılır. `cardboard` kağıda, `trash` ise diğer sınıfına eşlenir. `trash` sınıfı karışık malzemeler içerebildiğinden etiketleri kontrol edin.

```powershell
.\.venv311\Scripts\python.exe src\import_trashnet.py
.\.venv311\Scripts\python.exe src\prepare_custom_dataset.py
```

### 6. RealWaste Veri Setini Ekleme
RealWaste klasörü proje dizininin yanında `realwaste-main\RealWaste` konumunda olmalıdır. Sınıf eşlemesi: `Cardboard` ve `Paper` → `PAPER`; `Plastic` → `PLASTIC`; `Glass` → `GLASS`; `Metal` → `METAL`; `Food Organics`, `Miscellaneous Trash`, `Textile Trash` ve `Vegetation` → `OTHER`. Bu eşleme gerçek geri dönüşüm kurallarına göre gözden geçirilmelidir.

RealWaste kaynağı CC BY-NC-SA 4.0 lisanslıdır; kaynağı atıfla belirtin, ticari olmayan kullanım ve aynı lisansla paylaşım koşullarına uyun. Bu veri setiyle eğitilen model/ağırlıkların paylaşımında da lisans yükümlülüklerini kontrol edin.

Atıf: Single, S., Iranmanesh, S., & Raad, R. (2023). *RealWaste: A Novel Real-Life Data Set for Landfill Waste Classification Using Deep Learning*. Information, 14(12), 633. https://doi.org/10.3390/info14120633

```powershell
.\.venv311\Scripts\python.exe src\import_realwaste.py
.\.venv311\Scripts\python.exe src\prepare_custom_dataset.py
```

### 7. Modeli Yeniden Eğitme
```powershell
.\.venv311\Scripts\python.exe -u src\train.py --epochs 8
```
Mevcut en iyi checkpoint üzerinden devam etmek için `--resume` kullanın:
```powershell
.\.venv311\Scripts\python.exe -u src\train.py --resume --epochs 6 --lr 0.0001
```

### 8. Test Seti Değerlendirme Raporu Alma
```powershell
.\.venv311\Scripts\python.exe src\run_evaluation.py
```

Eğitim/veri hazırlama betikleri veri ve model yollarını proje klasörüne göre belirler; başka bir bilgisayardaki kullanıcı klasörüne bağlı değildir. TACO bölme işlemi görüntü bazında sınıf dağılımını gözetir. Eğitim sonundaki test raporu, doğrulamada en iyi bulunan model ağırlıklarıyla oluşturulur.

---

## 🔌 Donanım ve Mekatronik Entegrasyonu (Arduino / ESP32)
`src/bin_controller.py` modülü, görüntü işleme sonucunu fiziksel servo motor ve LED sinyallerine çevirir:
- **PAPER Servo (Pin 9):** 90° açılma, Mavi LED
- **PLASTIC Servo (Pin 10):** 90° açılma, Sarı LED
- **GLASS Servo (Pin 11):** 90° açılma, Yeşil LED
- **METAL Servo (Pin 12):** 90° açılma, Gri/Kırmızı LED
- İsteğe bağlı olarak USB/Seri Port üzerinden gerçek mikrodenetleyiciye doğrudan JSON komutları aktarabilir (`simulation_mode=False`).
