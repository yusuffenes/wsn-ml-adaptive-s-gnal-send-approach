# Cooja Simulation Dosyasi

Hazir dosya:
- `wsn_rpl_udp_base.csc`
- `wsn_realistic_1server_8clients.csc`

## Acma adimlari
1. Cooja acik olsun (`~/contiki-ng/tools/cooja` icinden `./gradlew run`).
2. Ust menuden `File -> Open simulation...`
3. Su dosyalardan birini sec:
   - `/mnt/c/Users/Yau/Documents/robotik/cooja/wsn_rpl_udp_base.csc`
   - `/mnt/c/Users/Yau/Documents/robotik/cooja/wsn_realistic_1server_8clients.csc` (onerilen)
4. Simulasyon acilinca `Start` ile calistir.

## Bos ekran durumunda
- `Window -> Simulation` penceresini ac.
- `Window -> Mote output` penceresini ac.
- Sonra `Start` bas.

## Not
- `wsn_rpl_udp_base.csc`: Contiki'nin `rpl-udp-cooja.csc` dosyasinin basit kopyasidir.
- `wsn_realistic_1server_8clients.csc`: Tek sunucu + sinirli istemci ve daha gerçekci radyo oranlari ile uretilmis senaryodur.
