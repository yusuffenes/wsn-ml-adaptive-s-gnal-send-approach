# Gercek Hayata Yakin Senaryo

## Senaryo
Ofis binasinda tek bir merkezi gateway (ID:1) ve 8 kablosuz sensor node var.
Sensorler farkli odalarda sicaklik/nem benzeri olcumleri merkeze gonderiyor.

Gercek hayata yakinlik icin:
- Tum nodelar ayni anda degil, farkli zamanlarda paket atar.
- Radyo basarim orani %100 degil (kayip var).
- Ag yogunluguna gore gecikme ve kayip artis etkisi gorulur.

## Bu projede neyi olcuyorsun?
- Periyodik gonderim
- Event-driven gonderim
- ML ile adaptif aralik secimi

Karsilastirma metrikleri:
- Toplam enerji
- PDR
- Ortalama gecikme
- Paket basina enerji

## Neden bu model oncekinden daha iyi?
- Cok fazla istemci yerine 1 server + 8 client ile daha anlasilir.
- UDP trafik var ama tum node'lar senkron patlama yapmiyor.
- ML hedefi daha belirsiz hale getirildi (gercek ortam gibi), bu nedenle model metriği gercekci olur.

## Dosyalar
- Cooja senaryosu: `cooja/wsn_realistic_1server_8clients.csc`
- Uretim scripti: `scripts/make_realistic_csc.py`
