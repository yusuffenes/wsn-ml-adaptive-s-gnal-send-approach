# Cooja Simülasyon Dosyası

Hazır dosya:
- `wsn_rpl_udp_base.csc`
- `wsn_realistic_1server_8clients.csc`

## Açma adımları
1. Cooja açık olsun (`~/contiki-ng/tools/cooja` içinden `./gradlew run`).
2. Üst menüden `File -> Open simulation...`
3. Şu dosyalardan birini seç:
   - `/mnt/c/Users/Yau/Documents/robotik/cooja/wsn_rpl_udp_base.csc`
   - `/mnt/c/Users/Yau/Documents/robotik/cooja/wsn_realistic_1server_8clients.csc` (önerilen)
4. Simülasyon açılınca `Start` ile çalıştır.

## Boş ekran durumunda
- `Window -> Simulation` penceresini aç.
- `Window -> Mote output` penceresini aç.
- Sonra `Start` bas.

## Not
- `wsn_rpl_udp_base.csc`: Contiki'nin `rpl-udp-cooja.csc` dosyasının basit kopyasıdır.
- `wsn_realistic_1server_8clients.csc`: Tek sunucu + sınırlı istemci ve daha gerçekçi radyo oranları ile üretilmiş senaryodur.
