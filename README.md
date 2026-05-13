# WSN Event-Driven vs Periyodik + ML Adaptif Örnekleme Projesi

Bu proje, Kablosuz Algılayıcı Ağları (WSN) dersi için aşağıdaki 3 stratejiyi aynı koşullarda karşılaştırır:

1. `periodic`: Sabit aralıklı gönderim
2. `event_driven`: Olay şiddetine göre gönderim
3. `adaptive_ml`: Ağ durumuna göre ML modelinin aralık seçmesi

Amaç: Endüstriyel makine titreşim izleme senaryosunda ağ yükünde enerji tüketimini azaltırken paket iletim başarısını (`PDR`) ve gecikmeyi kabul edilebilir seviyede tutmak.

## Özet

- Proje, endüstriyel makineden gelen titreşim (ivme) verisini WSN üzerinden farklı gönderim stratejileriyle karşılaştırır.
- Sentetik ama gerçekçi bir titreşim sinyali üretir, bunu olay şiddetine çevirir ve ağ kuyruk/enerji/delay etkilerini simüle eder.
- Hedef: Enerji tüketimini düşürürken PDR ve gecikmeyi dengede tutmak.

## Kullanılan Teknolojiler

- Python, NumPy, pandas
- scikit-learn (ML model), matplotlib (grafikler)
- uv (bağımlılık yönetimi)

## Sensör ve Gerçek Hayat Senaryosu

- Ana sensör: Titreşim/ivme sensörü (accelerometer). Seçilme nedeni: Makine sağlığı (balans bozukluğu, yatak aşınması, hızlı gevşeme) en erken titreşim genliği ve değişiminde görülür.
- Nasıl kullanılıyor: Her düğüm periyodik olarak titreşim genliğini ölçer; bu projede ölçüm `vibration_g` kolonu ile g cinsinden temsil edilir. Ardından iki ardışık ölçüm arasındaki değişimden `event_strength` türetilir.
- Örnek senaryo: Bir üretim hattında motor yatağı izlenir. Normalde düşük ve yavaş değişen titreşim vardır; arada yük değişimi veya mekanik sorunlar titreşim patlaması yaratır. Bu anlarda event-driven daha sık veri gönderir.
- Gerçek hayat kullanımı: Kestirimci bakım (predictive maintenance) için kritik anlarda daha sık veri gönderilir, stabil dönemlerde enerji tasarrufu sağlanır. Bu sayede WSN ömrü uzar ve servis dışı kalma süreleri azalır.

## Ders Bilgisi

- Ders: Kablosuz Algılayıcı Ağları
- Hoca: Hasan Serdar

## 1) Gereksinimler

- Windows 10/11
- WSL2 Ubuntu (22.04 veya 24.04 önerilir)
- `uv` (Python package manager)
- Git

İsteğe bağlı (gerçek WSN logu için):
- Contiki-NG + Cooja
- Java 11+

## 2) Kurulum (WSL2 Ubuntu)

### 2.1 Sistem paketleri

```bash
sudo apt update
sudo apt install -y build-essential git curl ca-certificates
```

### 2.2 `uv` kurulumu

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
uv --version
```

### 2.3 Projeyi aç

```bash
cd /mnt/c/Users/Yau/Documents/robotik
```

### 2.4 Ortamı oluştur ve bağımlılıkları kur

```bash
uv sync
```

## 3) Projeyi Çalıştırma

Tüm adımları tek komutla:

```bash
bash scripts/run_pipeline.sh
```

Manuel adımlar:

```bash
uv run python scripts/train_model.py
uv run python scripts/run_experiments.py
```

## 4) Üretilen Çıktılar

- `outputs/models/adaptive_interval_model.joblib`: Eğitilmiş ML modeli
- `outputs/model_metrics.txt`: MAE ve R2
- `outputs/csv/*.csv`: Simülasyon logları
- `outputs/summary_metrics.csv`: Strateji karşılaştırma tablosu
- `outputs/plots/*.png`: Grafikler
- `outputs/REPORT.md`: Otomatik rapor

## 5) Sunumda Kullanacağın Ana Metrikler

- `total_energy_mj`
- `pdr_percent`
- `mean_delay_ms`
- `energy_per_delivered_mj`
- `mean_interval` (adaptif modelin gönderim davranışı)

## 6) Contiki/Cooja Logu İle Entegrasyon

Bu repo varsayılan olarak sentetik (tekrarlanabilir) veriyle çalışır. Gerçek Cooja logu kullanmak istersen:

0. Önerilen daha gerçekçi senaryoyu oluştur:

```bash
uv run python scripts/make_realistic_csc.py --output cooja/wsn_realistic_1server_8clients.csc --clients 8
```

Sonra Cooja'da `File -> Open simulation` ile bu dosyayı aç:
`/mnt/c/Users/Yau/Documents/robotik/cooja/wsn_realistic_1server_8clients.csc`

1. Cooja logunu `data/raw/cooja.log` olarak kaydet.
2. Aşağıdaki parserı çalıştır (senin `ID:... [INFO: App] ...` formatını da destekler):

```bash
uv run python scripts/parse_contiki_logs.py data/raw/cooja.log --output data/raw/contiki_logs.csv
```

3. Parse edilen logdan eğitim datası üret:

```bash
uv run python scripts/build_training_from_contiki.py data/raw/contiki_logs.csv --output data/processed/training_data_from_contiki.csv
```

4. Modeli gerçek Cooja verisiyle eğit:

```bash
uv run python scripts/train_model.py --input-csv data/processed/training_data_from_contiki.csv
```

5. Karşılaştırma ve rapor:

```bash
uv run python scripts/run_experiments.py
```

Not: Cooja verisinden üretilen hedef artık daha belirsiz/gerçekçi olduğu için model skoru aşırı yüksek çıkmayabilir; bu normaldir.

## 7) Proje Yapısı

```text
.
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── outputs/
├── scripts/
│   ├── parse_contiki_logs.py
│   ├── run_experiments.py
│   ├── run_pipeline.sh
│   └── train_model.py
├── src/wsn_ml_adaptive/
│   ├── __init__.py
│   ├── analysis.py
│   ├── config.py
│   ├── ml_model.py
│   └── simulation.py
└── pyproject.toml
```

## 8) Kaynaklar

- Contiki-NG Energy monitoring:
  - https://docs.contiki-ng.org/en/master/doc/tutorials/Energy-monitoring.html
- Contiki-NG Cooja:
  - https://docs.contiki-ng.org/en/master/doc/tutorials/Running-Contiki-NG-in-Cooja.html
- ns-3 Energy framework:
  - https://www.nsnam.org/docs/models/html/energy.html

## 9) Senaryo Detayı (Endüstriyel Makine Titreşim İzleme)

- `vibration_g`: Zamanla değişen titreşim seviyesi (g). Normale yakın bir bant + periyodik drift + aralıklı titreşim patlamaları.
- `event_strength`: Bir önceki adıma göre titreşimdeki değişimden türetilen, 0-1 aralığında olay şiddeti.
- Event-driven strateji titreşim patlamalarında daha sık gönderim yapar; adaptif ML ise ağ yoğunluğuna göre aralığı optimize eder.

## 10) Sınırlar ve Geliştirme Fikri

- Bu sürümda ağ davranışı sentetik modelle oluşturulur.
- Ders kapsamında bir sonraki aşama olarak Cooja loglarından doğrudan özellik çıkarmak ve modeli o veriyle yeniden eğitmek önerilir.
