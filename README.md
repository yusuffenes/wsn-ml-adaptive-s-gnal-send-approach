# WSN Event-Driven vs Periyodik + ML Adaptif Ornekleme Projesi

Bu proje, Kablosuz Algilayici Aglari (WSN) dersi icin asagidaki 3 stratejiyi ayni kosullarda karsilastirir:

1. `periodic`: Sabit aralikli gonderim
2. `event_driven`: Olay siddetine gore gonderim
3. `adaptive_ml`: Ag durumuna gore ML modelinin aralik secmesi

Amac: Endustriyel makine titresim izleme senaryosunda ag yukunde enerji tuketimini azaltirken paket iletim basarisini (`PDR`) ve gecikmeyi kabul edilebilir seviyede tutmak.

## Ozet

- Proje, endustriyel makineden gelen titresim (ivme) verisini WSN uzerinden farkli gonderim stratejileriyle karsilastirir.
- Sentetik ama gercekci bir titresim sinyali uretir, bunu olay siddetine cevirir ve ag kuyruk/enerji/delay etkilerini simule eder.
- Hedef: enerji tuketimini dusururken PDR ve gecikmeyi dengede tutmak.

## Kullanilan Teknolojiler

- Python, NumPy, pandas
- scikit-learn (ML model), matplotlib (grafikler)
- uv (bagimlilik yonetimi)

## Sensor ve Gercek Hayat Senaryosu

- Ana sensor: titresim/ivme sensoru (accelerometer). Secilme nedeni: makine sagligi (balans bozuklugu, yatak asinmasi, hizli gevseme) en erken titresim genligi ve degisiminde gorulur.
- Nasil kullaniliyor: her dugum periyodik olarak titresim genligini olcer; bu projede olcum `vibration_g` kolonu ile g cinsinden temsil edilir. Ardindan iki ardarik olcum arasindaki degisimden `event_strength` uretilir.
- Ornek senaryo: bir uretim hattinda motor yatagi izlenir. Normalde dusuk ve yavas degisen titresim vardir; arada yuk degisimi veya mekanik sorunlar titresim patlamasi yaratir. Bu anlarda event-driven ve adaptif stratejiler daha sik gonderim yaparak arizayi erken yakalar.
- Gercek hayat kullanimi: kestirimci bakim (predictive maintenance) icin kritik anlarda daha sik veri gonderilir, stabil donemlerde enerji tasarrufu saglanir. Bu sayede WSN omru uzar ve servis disi kalma riski azalir.

## Ders Bilgisi

- Ders: Kablosuz Algilayici Aglari
- Hoca: Hasan Serdar

## 1) Gereksinimler

- Windows 10/11
- WSL2 Ubuntu (22.04 veya 24.04 onerilir)
- `uv` (Python package manager)
- Git

Istege bagli (gercek WSN logu icin):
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

### 2.3 Projeyi ac

```bash
cd /mnt/c/Users/Yau/Documents/robotik
```

### 2.4 Ortami olustur ve bagimliliklari kur

```bash
uv sync
```

## 3) Projeyi Calistirma

Tum adimlari tek komutla:

```bash
bash scripts/run_pipeline.sh
```

Manuel adimlar:

```bash
uv run python scripts/train_model.py
uv run python scripts/run_experiments.py
```

## 4) Uretilen Ciktilar

- `outputs/models/adaptive_interval_model.joblib`: Egitilmis ML modeli
- `outputs/model_metrics.txt`: MAE ve R2
- `outputs/csv/*.csv`: Simulasyon loglari
- `outputs/summary_metrics.csv`: Strateji karsilastirma tablosu
- `outputs/plots/*.png`: Grafikler
- `outputs/REPORT.md`: Otomatik rapor

## 5) Sunumda Kullanacagin Ana Metrikler

- `total_energy_mj`
- `pdr_percent`
- `mean_delay_ms`
- `energy_per_delivered_mj`
- `mean_interval` (adaptif modelin gonderim davranisi)

## 6) Contiki/Cooja Logu Ile Entegrasyon

Bu repo varsayilan olarak sentetik (tekrarlanabilir) veriyle calisir. Gercek Cooja logu kullanmak istersen:

0. Onerilen daha gercekci senaryoyu olustur:

```bash
uv run python scripts/make_realistic_csc.py --output cooja/wsn_realistic_1server_8clients.csc --clients 8
```

Sonra Cooja'da `File -> Open simulation` ile bu dosyayi ac:
`/mnt/c/Users/Yau/Documents/robotik/cooja/wsn_realistic_1server_8clients.csc`

1. Cooja logunu `data/raw/cooja.log` olarak kaydet.
2. Asagidaki parseri calistir (senin `ID:... [INFO: App] ...` formatini da destekler):

```bash
uv run python scripts/parse_contiki_logs.py data/raw/cooja.log --output data/raw/contiki_logs.csv
```

3. Parse edilen logdan egitim datasi uret:

```bash
uv run python scripts/build_training_from_contiki.py data/raw/contiki_logs.csv --output data/processed/training_data_from_contiki.csv
```

4. Modeli gercek Cooja verisiyle egit:

```bash
uv run python scripts/train_model.py --input-csv data/processed/training_data_from_contiki.csv
```

5. Karsilastirma ve rapor:

```bash
uv run python scripts/run_experiments.py
```

Not: Cooja verisinden uretilen hedef artik daha belirsiz/gercekci oldugu icin model skoru asiri yuksek cikmayabilir; bu normaldir.

## 7) Proje Yapisi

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

## 9) Senaryo Detayi (Endustriyel Makine Titresim Izleme)

- `vibration_g`: Zamanla degisen titresim seviyesi (g). Normale yakin bir bant + periyodik drift + aralikli titresim patlamalari.
- `event_strength`: Bir onceki adima gore titresimdeki degisimden turetilen, 0-1 araliginda olay siddeti.
- Event-driven strateji titresim patlamalarinda daha sik gonderim yapar; adaptif ML ise ag yogunluguna gore araligi optimize eder.

## 10) Sinirlar ve Gelistirme Fikri

- Bu surumda ag davranisi sentetik modelle olusturulur.
- Ders kapsaminda bir sonraki asama olarak Cooja loglarindan dogrudan ozellik cikarmak ve modeli o veriyle yeniden egitmek onerilir.
