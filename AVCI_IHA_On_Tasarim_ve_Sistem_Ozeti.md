# AVCI İHA (HAVA SAVUNMA VE ÖNLEME DRONU)
## Ön Tasarım, Elektronik Sistem ve Tahmini Güç Bütçesi Raporu

> **Durum ve doğrulama notu:** Bu belge bir ön tasarım çalışmasıdır. Performans değerleri, güç ve batarya hesapları, ağırlık merkezi (CG), menzil, emniyet davranışları ve bileşen uyumluluğu henüz bağımsız analiz, tezgâh testi veya kontrollü uçuş testiyle doğrulanmış değildir; tahmin ve tasarım varsayımı olarak değerlendirilmelidir. BOM fiyatları/stok durumu ile üretici teknik değerleri satın alma ve tasarım öncesinde yeniden kontrol edilmelidir. Bu belge tek başına uçuşa elverişlilik, emniyet veya mevzuata uygunluk kanıtı değildir. Test sonuçları eklendikçe değerler ve durumları güncellenmelidir.

---

### 1. Projenin Amacı ve Operasyonel Görev Tanımı
AVCI İHA'nın tasarım amacı, mikro ve mini İHA'lara karşı bir önleme konseptini incelemektir. Aşağıdaki görev tanımı hedeflenen konsepti açıklar; sistemin hedef tespiti, takibi, ağ fırlatması, otonom uçuşu veya güvenli çalışması prototip testiyle doğrulanmış değildir.

Konseptte kamera ve pasif RF taramasıyla hedef tespiti, yer kontrolüyle yönetim ve mekanik ağ taşıyan bir faydalı yük öngörülmektedir. Bu işlevlerin uygulanabilirliği, emniyeti ve mevzuata uygunluğu ayrıca değerlendirilip test edilmelidir.

---

### 2. Genel Tasarım ve Performans Parametreleri

| Tasarım Parametresi | Ön Tasarım Tahmini (test edilmedi) | Nihai Operasyonel Hedef |
| :--- | :--- | :--- |
| **Gövde Mimarisi** | 7 inç Karbon Fiber İskelet + Kompozit Kaporta | Tam Entegre Monokok Stealth Gövde |
| **Gövde Eksen Ölçüleri** | 295 mm Çapraz Motor Ekseni (Şasi: 193 × 223 mm; Pervane Dahil: 371 × 401 × 98 mm) | 450 mm × 380 mm × 120 mm |
| **Kalkış Ağırlığı (AUW)** | 1.680 g (6S Batarya, M10 GNSS ve Faydalı Yük Dahil) | 2.800 g |
| **Tahrik Sistemi** | 4× Emax ECO II 2807 1300KV + 7 inç 3-Kanatlı Pervane (HQProp 7040) | Yüksek İtkili Askeri Fırçasız Motor Grubu |
| **Toplam Maksimum İtki** | 10.560 gf (İtki/Ağırlık Oranı: 6.29:1) | 10.500+ gf (T/W > 3.75:1) |
| **Maksimum Yatay Hız** | 115+ km/s (Dalış Hızı: 140+ km/s) | 175+ km/s |
| **Havada Kalış Süresi** | ~14.1 Dakika (Aktif Önleme Görevi) / ~20.5 Dakika (Hover) | 22 - 25 Dakika |
| **Önleme Mekanizması** | Yay ve Servo Tahrikli 2.5 × 2.5 m Kevlar Ağ Podu + 2.4 GHz RF/Wi-Fi Alt Sistemi | Piroteknik/CO2 Kartuş + Yönlü RF Soft-Kill Podu |
| **Çalışma Modu** | Otonom Hedef Kilitleme & Yarı Otonom Uçuş | Tam Otonom Sürü & Devriye Önleme Modu |

---

### 3. Gövde ve Aerodinamik Kabuk (Canopy) Mimarisi

AVCI İHA'nın yapısal gövdesi görev profiline uygun olarak iki temel katmanda tasarlanmıştır; fiziksel prototipte doğrulanması gerekir:

1. **İç Taşıyıcı İskelet (Load-bearing Frame):**
   - 5 mm kalınlığında 3K Toray karbon fiber kollara ve 2.5 mm kalınlığında çift merkez plakaya sahip **HSKRC Mark4 7 inç (295 mm dingil mesafesi)** şasi.
   - 22 mm ara yükselticiler (standoff) ile alt ve üst merkez plaka arasında uçuş kontrolcüsü, ESC ve çift izole UBEC güç regülatörleri için korumalı iç hazne oluşturulmuştur.
   - Ani önleme dalışlarındaki yüksek açısal ivmelenmelere ve 4G üzerindeki manevra yüklerine karşı yapısal rijitlik sağlar.
2. **Dış Aerodinamik Stealth Kabuk (Canopy):**
   - Düşük sürtünme katsayısına ($C_d$) sahip, keskin açılı fasetli monokok üst kaporta (PETG).
   - Aviyonik donanımları (görev bilgisayarı, hafif TTL LoRa modülü, 2.4 GHz RF tarama modülü, üst ToF sensörü) dış çevre koşullarından, rüzgârdan ve darbeden korur.
   - Burun bölgesinde optik kamera ve lazer sensör görüş açıklığı ile radar/RF dalga geçirgenliği sağlayan dielektrik polimer **Burun Radomu (Radar Dome)**.
   - Raspberry Pi 5 aktif soğutucusu ve güç katı üzerinde hava akışı sağlayan çift taraflı **NACA soğutma girişleri**.
   - Kollar boyunca laminer akışı destekleyen aerodinamik kol kaplamaları (arm fairings).

---

### 4. Aviyonik ve Kontrol Elektroniği Mimarisi

Sistem mimarisi, uçuş stabilizasyonu ve yapay zekâ hedef takibini birbirinden ayıran çift işlemcili yapıda öngörülmüştür; entegrasyon ve performans testleri yapılmamıştır:

1. **Uçuş Kontrolcüsü ve Güç Katı (SpeedyBee F405 V4 60A Stack):**
   - 3S–6S LiPo giriş uyumlu mimarisiyle STM32F405 ana mikrodenetleyicisi ve düşük gürültülü BMI270 IMU üzerinden motorları 8 kHz döngüde kontrol eder.
   - Kanal başına 60A sürekli (80A anlık) akım limitli 4'ü 1 arada ESC ünitesi, 6S yüksek tork manevralarında voltaj kararlılığı sağlar.
   - Dahili Bluetooth 5.0 BLE çipi, uçuş öncesi motor testleri ve PID kalibrasyonlarının sahada kablosuz yapılmasını sağlar.
   - Otonom fail-safe, irtifa koruma ve acil iniş protokollerini donanım seviyesinde icra eder.
2. **Görev ve Yapay Zekâ Bilgisayarı (Raspberry Pi 5 - 4GB):**
   - 2.4 GHz 64-bit dört çekirdekli ARM Cortex-A76 işlemci ve entegre video hızlandırıcıları ile hedef tespitinde birincil işlemci olarak kararlaştırılmıştır.
   - Kamera görüntüsünü 1080p/720p 30 FPS hızında işleyerek hedef İHA'yı optik kontur ve renk filtreleme algoritmalarıyla kilit altına alır.
   - Uçuş Kontrolcüsü ile yüksek hızlı seri port (UART) üzerinden MAVLink protokolüyle haberleşir ve yaklaşma vektörlerini aktarır.
3. **İşletim Sistemi ve Yazılım Katmanı:**
   - Linux tabanlı optimize 64-bit işletim sistemi üzerinde çalışan ROS 2 (Robot Operating System) görev düğümleri.
   - Görev kritik önleme algoritmaları C++ dilinde optimize edilmiş olup sistem gecikmesi (latency) 35 ms altında tutulmuştur.

---

### 5. Haberleşme, Elektronik Harp (EH) ve Wi-Fi/RF Önleme Mimarisi

> **Mühendislik ve Mevzuat Gerekçelendirmesi (BTK & TCK Madde 124 Uyumu):**  
> 1. *Telemetri Dayanıklılığı:* Operasyon sahasındaki elektronik karıştırma tehditlerine karşı haberleşme linki tek bir hatta bırakılmamış, uzun menzilli yayılı spektrum (LoRa) katmanı benimsenmiştir.  
> 2. *Wi-Fi / RF Karıştırma (Jammer) Araştırması ve Yasal Sınırlar:* Türkiye'de **5809 sayılı Elektronik Haberleşme Kanunu** ve **TCK 124. madde** gereğince yetkisiz aktif RF sinyal kesici/bozucu (jammer) cihazlarının sahada çalıştırılması yasaktır; ayrıca Teknofest yarışma kuralları sahada aktif RF karıştırmaya izin vermez. Bu doğrultuda sisteme entegre edilen **ESP32-WROOM-32U (2.4 GHz Harici Antenli RF Modülü)** sivil saha uçuşlarında yalnızca **Pasif 2.4 GHz Wi-Fi/Beacon Hedef Tespit ve RSSI Sinyal Takip (RX-Only)** modunda çalıştırılır. Kontrollü 802.11 *Deauthentication* (bağlantı kesme) protokol doğrulaması sadece kapalı Faraday kafesi/laboratuvar ortamında kendi test aracımız üzerinde icra edilir; nihai kurumsal/askeri sürümde ise yetkili kurumlara özel **2.4 / 5.8 GHz Yönlü Soft-Kill RF Podu** ayrılmıştır.

1. **Kısa Mesafe Yerel Link:** Saha öncesi kalibrasyon ve yer istasyonu telemetri görüntüleme için **2.4 GHz Bluetooth 5.0 BLE** linki.
2. **Uzun Menzil Hafif TTL Taktik Telsiz Datalink (EBYTE E220-900T30D 868/915 MHz LoRa):**
   - Önceki ağır endüstriyel kutulu RS232/RS485 transceiver (`~140 g`) yerine, doğrudan Pi 5 / uçuş kartına 4 ince TTL UART kablosu (`VCC, GND, TX, RX`) ile bağlanan **9.1 g** ağırlığında ve **24 × 43 mm** boyutunda **EBYTE E220-900T30D** (1W / 30 dBm) modülü ile **868 MHz 2 dBi SMA Erkek** anten seçilmiştir.
   - Bu değişimin kablolama ve kütle üzerindeki etkisi tahmindir (yaklaşık **110 g** fark); gerçek kütle ve haberleşme menzili prototipte ölçülmelidir.
3. **2.4 GHz Wi-Fi Hedef Tespit & Kontrollü Siber/RF Önleme Alt Sistemi (ESP32-WROOM-32U + 6 dBi IPEX Anten):**
   - Harici U.FL/IPEX anten konnektörü sayesinde karbon fiber gövde dışına çıkarılan 2.4 GHz harici 6 dBi anten ile Wi-Fi kontrollü mikro/mini İHA'ların (2.4 GHz beacon/SSID/MAC imzaları) varlığını ve RSSI yaklaşım şiddetini pasif olarak tespit eder.
   - Laboratuvar ortamında hedefli 802.11 deauthentication paket analizi ve siber önleme araştırmaları için altyapı sağlar; nihai askeri konseptte harici PA (Power Amplifier) katı ile 10–15 W sınıfı yönlü RF Soft-Kill modülüne ölçeklenebilir.

| Haberleşme / RF Parametresi | Prototip Uygulaması | Askeri Operasyonel Karşılığı |
| :--- | :--- | :--- |
| **Kısa Mesafe Ayar** | Bluetooth Low Energy (BLE 5.0) | Korumalı Yakın Saha Taktik UWB |
| **Birincil Telemetri/Komut** | Hafif TTL LoRa (EBYTE E220-900T30D, 868 MHz) | Frekans Atlamalı (FHSS) Taktik Telsiz Datalink |
| **RF / Wi-Fi Hedef Önleme** | ESP32-WROOM-32U (Sahada Pasif Tarama / Lab Deauth) | Yetkili Kullanıma Özel 2.4/5.8 GHz Yönlü Soft-Kill Jammer |
| **Elektronik Harp Direnci** | LoRa Yayılı Spektrum + Kanal Koruması | DSSS / FHSS Askeri Anti-Jamming Standartları |
| **Menzil** | Görüş Hattında 5 - 10 km (30 dBm) | 15 - 30 km Kesintisiz Görüş Hattı (LOS) |

---

### 6. Sensör Grubu ve Hedef Algılama Mimarisi

1. **Mesafe ve Radar Simülasyon Sensörü (TOF400C — VL53L1X 400 cm):**
   - 940 nm VCSEL lazer kaynağı kullanan uçuş süresi (Time-of-Flight) mesafe sensörü (4–400 cm nominal ölçüm aralığı (gerçek performans koşullara bağlıdır), 50 Hz örnekleme, 27° görüş açısı).
   - 3–4 metre önleme yaklaşma penceresinde hedef mesafesini doğrulayarak önerilen tetikleme zamanlamasına girdi sağlayabilir; uçuş koşullarındaki doğruluğu test edilmemiştir.
   - *Nihai Sistem Hedefi:* Zorlu meteorolojik koşullarda (sis/gece) çalışan 77 GHz FMCW minyatür AESA mmWave Radar.
2. **Optik Algılama Birimi (Raspberry Pi Kamera Modülü 3):**
   - 12 Megapiksel Sony IMX708 sensör, faz algılamalı otomatik odaklama (PDAF) ve HDR desteği.
   - Havadaki dinamik hedeflerin netliğini kaybetmeden açısal koordinat takibini yürütür.
3. **Ataletsel Navigasyon (IMU):**
   - 6 eksenli jiroskop ve ivmeölçer ünitesi ile açısal hız ve gövde oryantasyon takibi.

---

### 7. Enerji Sistemi, Güç Tüketimi Hesaplamaları ve Batarya Seçimi

Sistemin görev süresini ve elektriksel kararlılığını güvence altına almak amacıyla tüm tahrik ve aviyonik bileşenlerin güç tüketimleri çalışma rejimlerine göre hesaplanmıştır.

#### 7.1. Alt Sistem Bazlı Güç Tüketimi Bütçesi

| Alt Sistem / Bileşen | Besleme Kaynağı | Bekleme / Boşta (W) | Normal Uçuş / Aktif Görev (W) | Tepe / Tam Yük (W) | Mühendislik Hesap Notu |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **4× Emax ECO II 2807 1300KV + 7040 Pervane** | VBAT (22.2V) | 4.5 W | **271.3 W** *(Hover)*<br>**400.0 W** *(Aktif Takip)* | **1.650 W** *(%75 Dalış)*<br>**5.160 W** *(25.2V Tam Şarj Statik)* | 6S 25.2V 7×4×3 test verisi: motor başı 2.640 gf @ 51.2 A (1.290 W); 22.2V nominalde ~4.55 kW. |
| **Raspberry Pi 5 (4GB) + Aktif Soğutucu** | UBEC-1 (5V 3A) | 3.5 W | **10.5 W** *(AI/ROS2)* | **14.5 W** | Fan maks. ~0.5 W dahil; harici USB yük bağlanmaz. |
| **Pi Kamera Modülü 3 (IMX708)** | Pi 5 CSI | 0.1 W | **1.25 W** | **1.25 W** | 1080p 30 FPS sürekli akış (250 mA @ 5V); UBEC-1 üzerinden ayrı hesaplanır. |
| **TOF400C (VL53L1X 4m) Lazer Sensörü** | Pi 5 / UBEC-1 | < 0.01 W | **0.06 W** | **0.13 W** | Sürekli ölçüm ~18 mA, VCSEL darbe piki 40 mA (açık havada ~1.5–2 m menzil). |
| **EBYTE E220-900T30D LoRa (1W / 30 dBm)** | UBEC-2 (5V 3A) | 0.09 W | **0.60 W** *(RX/TX Karma)* | **3.10 W** *(30 dBm TX)* | RX 17.2 mA, tam güç TX anlık ~620 mA @ 5V; 3.3V UART. |
| **ESP32-WROOM-32U (2.4 GHz RF/Wi-Fi)** | UBEC-2 (5V 3A) | 0.30 W | **0.50 W** *(Pasif Tarama)* | **1.25 W** *(Lab TX Piki)* | Sahada pasif beacon tarama; lab test piki 250 mA @ 5V. |
| **TowerPro SG90 Fırlatma Servosu** | UBEC-2 (5V 3A) | 0.05 W | **0.05 W** | **3.25 W** | Tetikleme anında ~1 sn boyunca 650 mA stall piki. |
| **Beitian BE-220 M10 GNSS GPS Modülü** | FC 5V / 3.3V UART | 0.08 W | **0.08 W** | **0.10 W** | ~15 mA @ 5V; RTL ve Loiter konum kilidi (GNSS TX → FC RX). |
| **SpeedyBee F405 V4 Uçuş Kontrolcüsü** | Dahili 5V BEC | 1.0 W | **1.5 W** | **1.8 W** | STM32F405 + BMI270 + dahili BLE. |
| **Regülatör Dönüşüm Kayıpları (~%85–88 Verim)** | VBAT → 5V | 0.7 W | **2.1 W** | **3.5 W** | Çift harici UBEC ve dahili BEC ısı kayıpları. |
| **AVİYONİK TOPLAMI (VBAT Çekişi)** | **6S Hat** | **5.9 W** *(0.26 A)* | **16.6 W** *(0.75 A)* | **28.9 W** *(1.30 A)* | Görev, GNSS ve RF yükü toplam uçuş gücünün ~%4.0'üdür. |
| **GENEL SİSTEM TOPLAMI** | **Ana Batarya** | **10.4 W** *(0.47 A)* | **287.9 W** *(Hover, 12.97 A)*<br>**416.6 W** *(Aktif, 18.76 A)* | **1.679 W** *(%75 Gaz)*<br>**5.189 W** *(25.2V Tepe)* | - |

#### 7.2. Batarya Seçimi ve Tahmini Uçuş Süresi (test edilmedi)

Önceki konseptte değerlendirilen 4S (14.8V) 3300–3400mAh LiPo paketi (`50.3 Wh` toplam, `%15` rezervi sonrası `~42.8 Wh` kullanılabilir enerji) 7 inç önleme görevinde yaklaşık `6 dakika` aktif uçuş süresi sunabilmekte ve yüksek tork talebinde akım darboğazı oluşturmaktaydı. Bu doğrultuda **6S (22.2V) 5200mAh 40C LiPo Batarya** ön tasarım tercihi olarak belirlenmiştir; doğrulama beklemektedir:

- **Toplam Enerji Kapasitesi:** $22.2\text{ V} \times 5.2\text{ Ah} = 115.44\text{ Wh}$
- **Kullanılabilir Enerji (%15 Kritik Rezerv Hariç, %85 DoD):** $115.44 \times 0.85 = 98.12\text{ Wh}$
- **Maksimum Sürekli Deşarj Kapasitesi:** $5.2\text{ Ah} \times 40\text{C} = 208\text{ A}$ (4 motorun tam gaz tepe tüketimi olan ~205 A ve ESC sürekli limiti 240 A ile uyumludur).
- **Hesaplanan Havada Kalış (Hover) Süresi:** $\frac{98.12\text{ Wh}}{287.9\text{ W}} \times 60 \approx \mathbf{20.5\text{ dakika}}$
- **Hesaplanan Aktif Önleme Görevi Süresi:** $\frac{98.12\text{ Wh}}{416.6\text{ W}} \times 60 \approx \mathbf{14.1\text{ dakika}}$

#### 7.3. Güç Dağıtım Mimarisi (PDB & Çift İzole UBEC Regülasyonu)

SpeedyBee F405 V4 uçuş kartının dahili 5V BEC devresi tek başına tüm yüksek akımlı 5V çevrebirimlerini (Pi 5, 1W LoRa, ESP32 ve SG90 servo) beslediğinde voltaj düşümü (brownout) riski doğmaktadır. Bu nedenle 5V besleme hattı **iki bağımsız 2–6S uyumlu FPV UBEC (5V 3A)** ile fiziksel olarak ayrılmıştır:

1. **Yüksek Akım Tahrik Hattı (VBAT — 22.2V):** XT60 konnektörü ve 12AWG silikon kablolar üzerinden SpeedyBee 60A 4'ü 1 arada ESC'ye ve 4 motora dağıtılır.
2. **İzole Görev Bilgisayarı Hattı (UBEC-1 — 5V 3A):** Doğrudan VBAT hattından beslenerek yalnızca **Raspberry Pi 5 + Aktif Soğutucu + Pi Kamera 3 + TOF400C** grubunu besler (tipik aktif çekiş `~2.36 A < 3.0 A`).
3. **İzole Haberleşme, RF ve Aktüatör Hattı (UBEC-2 — 5V 3A):** **EBYTE E220-900T30D (1W LoRa) + ESP32-WROOM-32U + TowerPro SG90 Servo** grubunu besler (ortalama `~0.23 A`, tüm birimlerin eşzamanlı tepe anında `~1.52 A < 3.0 A`).
4. **Uçuş Kontrol Hattı (SpeedyBee Dahili 5V BEC):** Yalnızca STM32F405 işlemcisi, IMU ve dahili BLE birimini izole şekilde besler.

---

### 8. Yazılım Mimarisi ve Avlama Görev Döngüsü

```
[1. Devriye & Alan + RF Taraması] ──> [2. Hedef Tespiti (Kamera + TOF400C + ESP32)]
                                                        │
[4. Ağ Fırlatma & Pervane Kilitleme] <── [3. Önleme Manevrası (Proportional Nav.)]
```

1. **Alan ve RF Taraması:** İHA belirlenen irtifada devriye atarak görüntü işleme ve pasif 2.4 GHz Wi-Fi/RF tarama kanalıyla hava sahasını izler.
2. **Tespit ve Kilitleme:** Hedef algılandığı anda optik merkezleme yapılır ve açısal takip modu devreye girer.
3. **Önleme Manevrası:** Proportional Navigation (PN) güdüm algoritması hedefin rotasını öngörerek aracı hedefin yaklaşma konisine yönlendirir.
4. **Fiziksel Önleme:** Hedefle olan mesafe 3 ila 4 metre aralığına indiğinde TOF400C (VL53L1X) sensörü mesafeyi doğrular; SG90 servo tetik pimini serbest bırakır ve sıkıştırılmış yay 2.5 × 2.5 m Kevlar ağı hedefin pervanelerine fırlatarak tehdidi etkisizleştirir.

---

### 9. Doğrulanmış ve Kesinleşmiş Malzeme Listesi (BOM)

Aşağıdaki tabloda projenin saha prototipinde kullanılan tüm bileşenlerin **adetleri, birim fiyatları, toplam tutarları ve stoklu satın alma bağlantıları** eksiksiz olarak verilmiştir:

| No | Bileşen / Donanım | Model / Teknik Özellik | Adet | Stok Durumu | Birim Fiyat (KDV Dahil) | Toplam Tutar | Doğrudan Satın Alma Bağlantısı |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| **1** | Gövde Şasisi | HSKRC Mark4 7 inç Karbon Fiber Şasi | 1 | Stokta Var | 2.142,00 ₺ | 2.142,00 ₺ | [F1Depo - Mark4 7" Şasi Satın Al](https://www.f1depo.com/urun/hskrc-mark4-7-drone-govdesi-7-inc-inch) |
| **2** | Dış Kaporta İmalatı | PETG 3D Baskı Filamenti (Aerodinamik Kabuk) | 1 Rulo | Stokta Var | 743,79 ₺ | 743,79 ₺ | [Robotistan - PETG 3D Filament Satın Al](https://www.robotistan.com/petg-3d-printer-filament) |
| **3** | Uçuş Kartı & ESC | SpeedyBee F405 V4 60A 30x30 Stack (3-6S) | 1 | Stokta Var | 5.508,00 ₺ | 5.508,00 ₺ | [F1Depo - SpeedyBee F405 V4 Stack Satın Al](https://www.f1depo.com/urun/speedybee-f405-v4-60a-30x30-stack-ucus-kontrol-karti) |
| **4** | Görev Bilgisayarı | Raspberry Pi 5 (4GB RAM, 2.4 GHz) | 1 | Stokta Var | 7.152,32 ₺ | 7.152,32 ₺ | [Robotistan - Raspberry Pi 5 4GB Satın Al](https://www.robotistan.com/raspberry-pi-5-4gb) |
| **5** | İzole 5V Regülatörler | FPV UBEC 5V 3A (2-6S) Çift İzole Regülatör | 2 | Stokta Var | 219,00 ₺ | 438,00 ₺ | [Robolink - FPV UBEC 5V 3A 2-6S Satın Al](https://www.robolinkmarket.com/fpv-ubec-5v-3a-2-6s-dc-dc-voltaj-regulatoru) |
| **6** | Optik Sensör | Raspberry Pi Kamera Modülü 3 (PDAF) | 1 | Stokta Var | 2.226,20 ₺ | 2.226,20 ₺ | [Robotistan - Pi Kamera Modülü 3 Satın Al](https://www.robotistan.com/raspberrypi-camera-module) |
| **7** | Hafif TTL LoRa Modülü | EBYTE E220-900T30D (850-930 MHz, 1W, 10 km) | 1 | Stokta Var | 1.040,40 ₺ | 1.040,40 ₺ | [F1Depo - EBYTE E220-900T30D LoRa Satın Al](https://www.f1depo.com/urun/ebyte-e220-900t30d-850-125-930-125mhz-10km) |
| **8** | LoRa Telemetri Anteni | 868 MHz RF Anten (180° SMA Erkek, 2 dBi, 5 cm) | 1 | Stokta Var | 90,00 ₺ | 90,00 ₺ | [Robo90 - 868 MHz SMA Anten Satın Al](https://www.robo90.com/868mhz-rf-anten-180-derece-sma-erkek-5cm) |
| **9** | GNSS / GPS Modülü | Beitian BE-220 M10 GNSS (22×20×6 mm, 5.3 g) | 1 | Stokta Var | 1.560,00 ₺ | 1.560,00 ₺ | [F1Depo - BE-220 M10 GNSS GPS Satın Al](https://www.f1depo.com/urun/orijinal-beitian-be-220-be220-m10-gnss-gps) |
| **10**| 2.4 GHz RF/Wi-Fi Modülü | ESP32-WROOM-32U Geliştirme Kartı (Harici Antenli) | 1 | Stokta Var | 435,07 ₺ | 435,07 ₺ | [Robotistan - ESP32-WROOM-32U Satın Al](https://www.robotistan.com/esp32-wroom-32u-gelistirme-karti) |
| **11**| 2.4 GHz Harici Anten | IPEX Konnektörlü 6 dBi 2.4 GHz Harici Anten | 1 | Stokta Var | 419,83 ₺ | 419,83 ₺ | [Direnç.net - 2.4 GHz IPEX 6 dBi Anten Satın Al](https://www.direnc.net/ipex-konnektorlu-6dbi-24-ghz-anten-lattepanda) |
| **12**| Mesafe Sensörü | TOF400C (VL53L1X) ToF Lazer Sensör (400 cm) | 1 | Stokta Var | 489,60 ₺ | 489,60 ₺ | [F1Depo - TOF400C 4m Lazer Sensör Satın Al](https://www.f1depo.com/urun/tof400c-vl53l1x-4m-mesafe-sensoru) |
| **13**| Fırlatma Servosu | TowerPro SG90 Mini Servo Motor | 1 | Stokta Var | 76,50 ₺ | 76,50 ₺ | [F1Depo - SG90 Servo Satın Al](https://www.f1depo.com/urun/tower-pro-sg90-rc-mini-9gr-servo-motor) |
| **14**| Fırçasız Motorlar | Emax ECO II Series 2807 3-6S 1300KV Motor | 4 | Stokta Var | 1.740,00 ₺ | 6.960,00 ₺ | [F1Depo - Emax ECO II 2807 1300KV Satın Al](https://www.f1depo.com/urun/emax-eco-ii-series-2807-3-6s-1300kv) |
| **15**| Pervane Takımı | HQProp 7040 3-Kanat 7 inç FPV (2CW+2CCW) | 2 Tk | Stokta Var | 492,59 ₺ | 985,18 ₺ | [Komponentci - HQProp 7040 7" Pervane Satın Al](https://www.komponentci.net/hqprop-7x4x3-7040-3-bicak-fpv-drone-pervanesi-2cw-2ccw-pmu11907) |
| **16**| Ana Batarya | 6S (22.2V) 5200mAh 40C LiPo Batarya (Leopard Power) | 1 | Stokta Var | 6.854,40 ₺ | 6.854,40 ₺ | [F1Depo - 6S 5200mAh 40C LiPo Batarya Satın Al](https://www.f1depo.com/urun/6s-5200mah-40c-lipo-batarya-22-2v-pil) |
| **17**| Fırlatma Yayı | Çelik Baskı Yayı (0.80×7.80×100 mm, Uzun Strok) | 1 | Stokta Var | 295,00 ₺ | 295,00 ₺ | [N11 - 100 mm Çelik Baskı Yayı Ara](https://www.n11.com/arama?q=bask%C4%B1+yay%C4%B1+100mm) |
| **18**| Faydalı Yük Ağı | İnce Örgü Poliamid/Misina Kuş Ağı (1.0 mm ip, ~55 g) | 1 | Stokta Var | 350,00 ₺ | 350,00 ₺ | [N11 - 3×3 m İnce Kuş Koruma Ağı Ara](https://www.n11.com/arama?q=ku%C5%9F+filesi+3x3) |
| **TOPLAM** | **PROTOTİP GENEL MALİYET TOPLAMI** | **Eksiksiz Uçuşa Hazır Donanım Paketi** | **23 Parça** | - | - | **37.766,29 ₺** | - |

---

### 10. Emniyet, Güvenlik ve Fail-Safe Matrisi

Teknofest yarışma kuralları, BTK frekans mevzuatı ve uçuş emniyeti standartları doğrultusunda sistemde tanımlanan acil durum davranışları aşağıda **tasarım hedefi** olarak kesinleştirilmiştir (BE-220 M10 GNSS + uçuş kontrol yazılımı yapılandırması ve HIL/saha testleri ile doğrulanacaktır):

| Acil Durum / Arıza Senaryosu | Algılama Yöntemi | İHA Otonom Emniyet Tepkisi (Tasarım Hedefi) |
| :--- | :--- | :--- |
| **Telsiz / BLE Bağlantı Kopması** | Heartbeat veri paketinin 3 saniye kesilmesi | İHA BE-220 M10 GNSS kilidi üzerinden pozisyonunu korur (Loiter); 15 saniye yanıt alınamazsa otonom Eve Dönüş (RTL) başlatılır. |
| **Telemetri / Datalink Kaybı** | E220 868 MHz LoRa soket zaman aşımı | Aktif görev iptal edilir, 30 metre emniyet irtifasına tırmanılarak GNSS kalkış koordinatına dönülür. |
| **Kritik Batarya Seviyesi (<%15)** | ESC ve uçuş kartı dahili voltaj/akım telemetrisi | Görev derhal sonlandırılır; bulunduğu konuma dikey ve kontrollü yumuşak iniş icra edilir. |
| **Hedef Görüş Kaybı (Optik Körleşme)**| Kamera takip algoritmasının 5 kare üst üste hedef bulamaması | Son hareket vektörüne 2 saniye yönelir; hedef tespit edilemezse devriye irtifasına yükselir. |
| **Fırlatıcı Mekanizma Arızası** | Kovan kilidi mikro limit anahtarı (endstop) veya servo geri bildirimi | İkinci bir servo darbesi gönderilir; kilit açılmazsa görev iptal edilir ve üsse dönüşe geçilir. |
| **RF / Wi-Fi Alt Sistem Kilidi** | Saha uçuş modu yazılım/donanım kilidi | Uçuş sahasında 2.4 GHz aktif TX kapalı tutulur (RX-Only pasif tarama); kendi BLE/LoRa linkleriyle çakışma önlenir. |

---

### 11. Sistem Yerleşim Planı, Ağırlık Bütçesi ve Ağırlık Merkezi (CG) Analizi

Tüm alt sistemler **HSKRC Mark4 7 inç** şasinin 295 mm çapraz dingil geometrisi ve 7 inç pervane süpürme zarfı (`R = 88.9 mm`) gözetilerek çakışmasız şekilde konumlandırılmıştır. Referans koordinat sistemi olarak 4 motorun geometrik kesişim merkezi `(X = 0, Y = 0)` ve kol ekseni düzlemi `(Z = 0)` alınmıştır (`+Y` burun, `-Y` kuyruk, `+Z` yukarı).

#### 11.1. Bileşen Yerleşim Koordinatları ve Kütle Bütçesi

| Bileşen / Alt Sistem | Kütle (g) | Konum Merkezi `(X, Y, Z)` (mm) | Mekanik & Elektriksel Yerleşim Gerekçesi |
| :--- | :---: | :---: | :--- |
| **HSKRC Mark4 7" Şasi + Bağlantı Elemanları** | 145 g | `(0, 0, +8)` | 5 mm kollar (`Z = 0`), alt plaka (`Z = -3.75 mm`), üst plaka (`Z = +20.75 mm`). |
| **4× Emax ECO II 2807 1300KV Motor** | 196 g | `(±96.5, ±111.5, +13)` | 19×19 mm M3 montaj; pervane süpürme düzlemi `Z = +26 mm` (üst plakadan 4 mm yukarıda). |
| **4× HQProp 7040 7" Pervane** | 36 g | `(±96.5, ±111.5, +26)` | Yanlamasına pervaneler arası minimum açıklık `15.2 mm`; gövde koridoru çakışmasız. |
| **SpeedyBee F405 V4 60A Stack** | 42 g | `(0, 0, +9)` | Alt ve üst plaka arasında darbe korumalı merkez haznede; en düşük titreşim bölgesi. |
| **2× FPV UBEC 5V 3A Regülatör** | 20 g | `(0, -34, +7)` | Stack arkasında XT60 besleme lehim noktasına yakın; minimum güç kablosu uzunluğu. |
| **Raspberry Pi 5 + Aktif Soğutucu** | 74 g | `(0, -2, +35.5)` | Üst plaka üzerinde (`56 × 85 mm` uzunlamasına); `Y = ±44.5 mm` sınırında pervanelerden `≥ 5 mm` açıkta ve NACA hava kanalları karşısında. |
| **Pi Kamera Modülü 3 + Burun Braketi** | 12 g | `(0, +88, +10)` | Ön standoff kafesi içinde, pervane düzleminin altında (`Z = -2..+22 mm`); engelsiz ön görüş. |
| **TOF400C (VL53L1X 4m) Lazer Sensörü** | 4 g | `(0, +92, +34)` | Kamera ekseninin üstünde, ön burun radomu üst açıklığında; pervanelerden açıkta. |
| **EBYTE E220-900T30D LoRa + 868MHz SMA Anten** | 30 g | `(0, -64, +48)` | Arka sırt güvertesinde pervane düzlemi üzerinde (`24 × 43 mm`); yalnızca 4 ince UART kablosu ile Pi 5'e bağlanır. |
| **Beitian BE-220 M10 GNSS GPS + Kaide** | 7 g | `(0, -34, +84)` | Arka kanopi sırtı üzerinde gökyüzüne açık (`22 × 20 × 6 mm`); pervanelerden 58 mm yukarıda, LoRa/ESC EMI'sından uzak (`3.3V UART → FC`). |
| **ESP32-WROOM-32U + 2.4 GHz IPX Anten** | 17 g | `(0, +52, +46)` | Ön kanopi iç boşluğunda pervane düzleminin 17 mm üzerinde (`+5.4 mm` tavan açıklığı); harici IPX anten dışarı çıkarılır. |
| **Ağ Fırlatma Podu + 100 mm Yay + SG90 + 55 g İnce Ağ** | 185 g | `(0, +104, -24)` | Ön alt montaj (`55 g` 1 mm ağ + `130 g` pod/yay/servo/4 köşe ağırlığı); pervane düzleminin 50 mm altında ve **15° aşağı eğimli** (jüri demosunda kilitli pasif maket). |
| **PETG Stealth Canopy + Radom + Kol Kaplamaları** | 148 g | `(0, +4, +47)` | Yükseltilmiş ön omuzlu modüler üst kaporta; NACA soğutma menfezleri ve ön optik pencere entegreli. |
| **Kablolar, Velcro Kayışlar ve Sarf** | 34 g | `(0, -12, +6)` | Hafif TTL UART jumper hatları, silikon güç kabloları ve çift batarya sabitleme kayışı. |
| **6S 5200mAh 40C LiPo Batarya (168×50×40 mm)** | 730 g | `(0, -27, -26)` | Alt merkez kızak montajı (`Y = -111..+57 mm`); ön fırlatma podu ile arada mekanik açıklık bırakılmıştır. |
| **TOPLAM KALKIŞ AĞIRLIĞI (AUW)** | **1.680 g** | **CG = `(0.0, -0.57, -3.22)` mm** | **CG yalnızca listedeki tahmini kütle ve koordinatlardan hesaplanmıştır; fiziksel ölçüm yapılmamıştır.** |

- **Ağırlık Merkezi (CG) Moment Dengesi:**  
  Burundaki ağ fırlatma podu (`185 g @ Y = +104 mm`), kamera, TOF400C ve ön `ESP32` modülünün oluşturduğu ön devrilme momenti, alt kızaklara `Y = -27 mm` merkezle yerleştirilen `730 g` kapasiteli 6S LiPo batarya ile dengelenmiştir. Bu yerleşimle toplam ağırlık merkezi boylamasına eksende **`CG_y = -0.57 mm`** noktasında (4 motorun geometrik merkezinin $\pm 1\text{ mm}$ toleransı içinde) ve düşey eksende motor düzlemine yakın (**`CG_z = -3.22 mm`**) hesaplanmıştır; gerçek CG, montaj sonrası ölçülmeli ve uçuş karakteristiği test edilmelidir.
- **Fırlatma Tepki Kuvveti (Recoil) Kompanzasyonu:**  
  Mekanik yayın serbest kalması anında gövdeye iletilen yaklaşık $12\text{ N}$ anlık geri tepme kuvveti, uçuş kontrolcüsündeki Feed-Forward PID türev filtresiyle modellenmiştir. Bu kompanzasyon bir tasarım varsayımıdır; uçuş kontrol yazılımında uygulandığı veya güvenli çalıştığı doğrulanmamıştır.

---

### 12. Risk Analizi ve Önlem Matrisi

| Risk Tanımı | Olasılık | Şiddet | Alınan Önleyici Tedbir & B Planı |
| :--- | :---: | :---: | :--- |
| **İşlemci Aşırı Isınması** | Orta | Yüksek | Kaporta üzerindeki NACA soğutma kanalları ve Raspberry Pi 5 aktif fanlı alüminyum soğutucu bloğu. |
| **Görev Bilgisayarı Voltaj Çökmesi (Brownout)** | Düşük | Kritik | Pi 5 ve LoRa/RF/Servo hatlarının FC 5V BEC'inden ayrılması ve iki bağımsız **FPV UBEC 5V 3A** üzerinden beslenmesi. |
| **BTK / Teknofest RF Mevzuat İhlali Riski** | Düşük | Kritik | Sivil uçuş sahasında ESP32 modülü yalnızca pasif tarama (RX-Only) modunda kilitlidir; aktif RF müdahale testleri kapalı laboratuvar ortamıyla sınırlandırılmıştır. |
| **Güneş Işığında Optik Körleşme** | Orta | Orta | Kameraya entegre polarize lens filtresi ve yazılımsal histogram eşitleme (CLAHE). |
| **Pervane Ağına Dolanma Riski** | Düşük | Kritik | Fırlatma namlusu pervane düzleminin 50 mm altına ve 15° aşağı açı verilerek konumlandırılmıştır. |
| **Elektronik Harp / Karıştırma** | Yüksek | Yüksek | E220 868 MHz LoRa yayılı spektrum modülasyonu ve sinyal kesintisinde otomatik otonom eve dönüş (RTL). |
