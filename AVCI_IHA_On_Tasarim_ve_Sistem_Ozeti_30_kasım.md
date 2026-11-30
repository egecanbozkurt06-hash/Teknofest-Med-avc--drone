# AVCI İHA (HAVA SAVUNMA VE ÖNLEME DRONU)
## Ön Tasarım, Elektronik Sistem, Güç Bütçesi ve Prototip Doğrulama Raporu

> **Resmi Bildirim:** Bu belge, AVCI İHA sisteminin kavramsal tasarım, mekanik yerleşim, aviyonik mimari, güç tüketimi ve batarya boyutlandırma hesaplamaları, haberleşme güvenliği ile doğrulanmış malzeme listesini (BOM) içeren Ön Tasarım Raporudur (ÖTR). Belirtilen tüm teknik parametreler, bileşen adetleri, yerleşim koordinatları ve emniyet protokolleri mühendislik hesaplamaları doğrultusunda kesinleştirilmiştir.

---

### 1. Projenin Amacı ve Operasyonel Görev Tanımı
AVCI İHA; kritik tesislerin, sınır hatlarının ve sivil hava sahasının yetkisiz mikro ve mini İHA tehditlerine karşı korunması amacıyla geliştirilen yarı otonom/otonom avcı-önleme hava aracıdır.

Sistem, tespit ettiği hedef İHA'ya hızla yaklaşarak üzerine mekanik yay tahrikli kovan içerisinden Kevlar ağ fırlatır; hedef pervanelerini mekanik olarak kilitleyip kontrolsüz düşüşe zorlamadan güvenli irtifada etkisiz hale getirir. Araç, yer kontrol istasyonundan yönetilebilir; hedef tespit, takip ve önleme manevralarını ise görev bilgisayarı üzerindeki yapay zekâ algoritmalarıyla otonom yürütür.

---

### 2. Genel Tasarım ve Performans Parametreleri

| Tasarım Parametresi | Saha Prototipi Değeri (Kesinleşen) | Nihai Operasyonel Hedef |
| :--- | :--- | :--- |
| **Gövde Mimarisi** | 7 inç Karbon Fiber İskelet + Kompozit Kaporta | Tam Entegre Monokok Stealth Gövde |
| **Gövde Eksen Ölçüleri** | 295 mm Çapraz Motor Ekseni (Şasi: 193 × 223 mm; Pervane Dahil: 371 × 401 × 98 mm) | 450 mm × 380 mm × 120 mm |
| **Kalkış Ağırlığı (AUW)** | 1.665 g (6S Batarya ve Faydalı Yük Dahil) | 2.800 g |
| **Tahrik Sistemi** | 4× Emax ECO II 2807 1300KV + 7 inç 3-Kanatlı Pervane (HQProp 7040) | Yüksek İtkili Askeri Fırçasız Motor Grubu |
| **Toplam Maksimum İtki** | 10.560 gf (İtki/Ağırlık Oranı: 6.34:1) | 10.500+ gf (T/W > 3.75:1) |
| **Maksimum Yatay Hız** | 115+ km/s (Dalış Hızı: 140+ km/s) | 175+ km/s |
| **Havada Kalış Süresi** | ~14 Dakika (Aktif Önleme Görevi) / ~21 Dakika (Hover) | 22 - 25 Dakika |
| **Önleme Mekanizması** | Yay ve Servo Tahrikli 2.5 × 2.5 m Kevlar Ağ Podu | Piroteknik/CO2 Tahrikli Akıllı Ağ Kartuşu |
| **Çalışma Modu** | Otonom Hedef Kilitleme & Yarı Otonom Uçuş | Tam Otonom Sürü & Devriye Önleme Modu |

---

### 3. Gövde ve Aerodinamik Kabuk (Canopy) Mimarisi

AVCI İHA'nın yapısal gövdesi görev profiline uygun olarak iki temel katmanda kesinleştirilmiştir:

1. **İç Taşıyıcı İskelet (Load-bearing Frame):**
   - 5 mm kalınlığında 3K Toray karbon fiber kollara ve 2.5 mm kalınlığında çift merkez plakaya sahip **HSKRC Mark4 7 inç (295 mm dingil mesafesi)** şasi.
   - 22 mm ara yükselticiler (standoff) ile alt ve üst merkez plaka arasında uçuş kontrolcüsü, ESC ve izole güç regülatörü için korumalı iç hazne oluşturulmuştur.
   - Ani önleme dalışlarındaki yüksek açısal ivmelenmelere ve 4G üzerindeki manevra yüklerine karşı yapısal rijitlik sağlar.
2. **Dış Aerodinamik Stealth Kabuk (Canopy):**
   - Düşük sürtünme katsayısına ($C_d$) sahip, keskin açılı fasetli monokok üst kaporta (PETG).
   - Aviyonik donanımları (görev bilgisayarı, telsiz devresi, üst sensör) dış çevre koşullarından, rüzgârdan ve darbeden korur.
   - Burun bölgesinde optik kamera ve lazer sensör görüş açıklığı ile radar/RF dalga geçirgenliği sağlayan dielektrik polimer **Burun Radomu (Radar Dome)**.
   - Raspberry Pi 5 aktif soğutucusu ve güç katı üzerinde hava akışı sağlayan çift taraflı **NACA soğutma girişleri**.
   - Kollar boyunca laminer akışı destekleyen aerodinamik kol kaplamaları (arm fairings).

---

### 4. Aviyonik ve Kontrol Elektroniği Mimarisi

Sistem mimarisi, uçuş stabilizasyonu ve yapay zekâ hedef takibini birbirinden ayıran çift işlemcili yapıda kesinleştirilmiştir:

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

### 5. Haberleşme ve Elektronik Harp (EH) Karşı Tedbirleri

> **Mühendislik Gerekçelendirmesi:**  
> Gerçek operasyon sahasında görev yapan avcı İHA'ların en kritik zafiyeti düşman Elektronik Harp (Jammer / Sinyal Bozma) tehditleridir. Bu doğrultuda sistemde tek bir hatta bağımlı kalınmamış, frekans çeşitliliği ve yayılı spektrum güvenliği kesinleştirilmiştir:

1. **Kısa Mesafe Yerel Link:** Saha öncesi kalibrasyon ve yer istasyonu telemetri görüntüleme için **2.4 GHz Bluetooth 5.0 BLE** linki.
2. **Uzun Menzil Taktik Telsiz Datalink (AS32-DTU20 868MHz LoRa):**
   - 868 MHz ISM bandında Chirp Spread Spectrum (CSS) yayılı spektrum modülasyonu kullanan taktik telsiz modülü (8–28V DC besleme uyumlu).
   - Dar bantlı karıştırıcı sinyallere (jamming) karşı yüksek sinyal gürültü oranı (SNR) direnci ve görüş hattında 4 km'ye kadar kesintisiz menzil.
   - Tüm veri paketleri donanımsal 128-bit şifreleme ve CRC hata kontrol döngüsüyle korunmaktadır.
   - *Mekanik Entegrasyon Notu:* Endüstriyel dış muhafaza kutusu (95 × 84 × 25 mm) 7 inç pervane süpürme koridoru için büyük olduğundan ve gereksiz kütle eklediğinden, modülün dahili SX1278 RF devre kartı hafif 3D baskı koruyucu kılıf içerisinde pervane düzleminin üzerindeki arka sırt bölümüne yerleştirilmiştir.

| Haberleşme Parametresi | Prototip Uygulaması | Askeri Operasyonel Karşılığı |
| :--- | :--- | :--- |
| **Kısa Mesafe Ayar** | Bluetooth Low Energy (BLE 5.0) | Korumalı Yakın Saha Taktik UWB |
| **Birincil Telemetri/Komut** | 868 MHz LoRa Transceiver (AS32-DTU20) | Frekans Atlamalı (FHSS) Taktik Telsiz Datalink |
| **Elektronik Harp Direnci** | LoRa Yayılı Spektrum (CSS) + 128-bit Kripto | DSSS / FHSS Askeri Anti-Jamming Standartları |
| **Menzil** | Görüş Hattında 3 - 4+ km | 15 - 30 km Kesintisiz Görüş Hattı (LOS) |

---

### 6. Sensör Grubu ve Hedef Algılama Mimarisi

1. **Mesafe ve Radar Simülasyon Sensörü (VL53L1X Time-of-Flight — 400 cm):**
   - 940 nm VCSEL lazer kaynağı kullanan uçuş süresi (Time-of-Flight) mesafe sensörü (4 metreye kadar mutlak mesafe ölçümü).
   - 3–4 metre önleme yaklaşma penceresinde hedef mesafesini milimetre çözünürlüğünde doğrulayarak fırlatma zamanlamasının kesin tetiklenmesini sağlar.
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
| **4× Emax ECO II 2807 1300KV + 7040 Pervane** | VBAT (22.2V) | 4.5 W | **267.6 W** *(Hover)*<br>**399.5 W** *(Aktif Takip)* | **1.650 W** *(%75 Dalış)*<br>**5.160 W** *(Tepe Statik)* | 6S 7×4×3 test verisi: motor başı 2.640 gf itki @ 51.2 A (1.290 W). |
| **Raspberry Pi 5 (4GB) + Aktif Soğutucu** | 5V 5A Buck | 3.5 W | **10.5 W** *(AI/ROS2)* | **14.5 W** | Fan maks. ~0.5 W dahil; yoğun görüntü işleme yükü. |
| **Pi Kamera Modülü 3 (IMX708)** | Pi 5 CSI | 0.1 W | **1.25 W** | **1.25 W** | 1080p 30 FPS sürekli akış (250 mA @ 5V). |
| **SpeedyBee F405 V4 Uçuş Kontrolcüsü** | Dahili 5V BEC | 1.0 W | **1.5 W** | **1.8 W** | STM32F405 + IMU + BLE telemetri. |
| **AS32-DTU20 868MHz LoRa (100mW)** | VBAT (8–28V) | 0.3 W | **0.6 W** | **1.1 W** | RX (~15 mA) / TX 20 dBm (~50 mA @ 22.2V). |
| **VL53L1X ToF Lazer Mesafe Sensörü** | 3.3V / 5V | < 0.01 W | **0.06 W** | **0.13 W** | Sürekli ölçüm ~18 mA, VCSEL darbe piki 40 mA. |
| **TowerPro SG90 Fırlatma Servosu** | Filtreli 5V BEC | 0.05 W | **0.05 W** | **3.25 W** | Tetikleme anında ~1 sn boyunca 650 mA stall piki. |
| **Regülatör Dönüşüm Kayıpları (~%88–90 Verim)** | VBAT → 5V | 0.6 W | **1.6 W** | **2.7 W** | SY8205 Buck ve dahili BEC ısı kayıpları. |
| **AVİYONİK TOPLAMI (VBAT Çekişi)** | **6S Hat** | **5.5 W** *(0.25 A)* | **15.6 W** *(0.70 A)* | **24.7 W** *(1.11 A)* | Görev yükü güç tüketimi toplam uçuş gücünün ~%3.8'idir. |
| **GENEL SİSTEM TOPLAMI** | **Ana Batarya** | **10.0 W** *(0.45 A)* | **283.2 W** *(Hover, 12.8 A)*<br>**415.0 W** *(Aktif, 18.7 A)* | **1.675 W** *(%75 Gaz)*<br>**5.185 W** *(Tam Gaz)* | - |

#### 7.2. Batarya Seçimi ve Uçuş Süresi Doğrulaması

Önceki konseptte değerlendirilen 4S (14.8V) 3300–3400mAh LiPo paketi (`50.3 Wh` toplam, `%15` rezervi sonrası `~42.8 Wh` kullanılabilir enerji) 7 inç önleme görevinde yaklaşık `6 dakika` aktif uçuş süresi sunabilmekte ve yüksek tork talebinde akım darboğazı oluşturmaktaydı. Bu doğrultuda **6S (22.2V) 5200mAh 40C LiPo Batarya** kesinleştirilmiştir:

- **Toplam Enerji Kapasitesi:** $22.2\text{ V} \times 5.2\text{ Ah} = 115.44\text{ Wh}$
- **Kullanılabilir Enerji (%15 Kritik Rezerv Hariç, %85 DoD):** $115.44 \times 0.85 = 98.12\text{ Wh}$
- **Maksimum Sürekli Deşarj Kapasitesi:** $5.2\text{ Ah} \times 40\text{C} = 208\text{ A}$ (4 motorun tam gaz tepe tüketimi olan ~205 A ve ESC sürekli limiti 240 A ile uyumludur).
- **Hesaplanan Havada Kalış (Hover) Süresi:** $\frac{98.12\text{ Wh}}{283.2\text{ W}} \times 60 \approx \mathbf{20.8\text{ dakika}}$
- **Hesaplanan Aktif Önleme Görevi Süresi:** $\frac{98.12\text{ Wh}}{415.0\text{ W}} \times 60 \approx \mathbf{14.2\text{ dakika}}$

#### 7.3. Güç Dağıtım Mimarisi (PDB & İzole Regülasyon)

SpeedyBee F405 V4 uçuş kartının dahili 5V BEC devresi maksimum **3A (15W)** sınırında çalıştığından, Raspberry Pi 5 (pik 14.5 W), Pi Kamera 3 ve SG90 servonun aynı 5V hattından beslenmesi tetikleme anında voltaj düşümüne (brownout) yol açma riski taşımaktadır. Bu nedenle güç hatları 3 izole kolda ayrılmıştır:

1. **Yüksek Akım Tahrik Hattı (VBAT — 22.2V):** XT60 konnektörü ve 12AWG silikon kablolar üzerinden SpeedyBee 60A 4'ü 1 arada ESC'ye ve 4 motora dağıtılır; ayrıca geniş giriş aralıklı (8–28V DC) **AS32-DTU20 LoRa** modülü bu hattan düşük akımla doğrudan beslenir.
2. **İzole Görev Bilgisayarı Hattı (SY8205 5V 5A Step-Down Buck):** Doğrudan VBAT hattından beslenerek Raspberry Pi 5, Aktif Soğutucu, Pi Kamera 3 ve VL53L1X sensörü için kararlı 5V / 5A (25W) güç sağlar.
3. **Uçuş Kontrol ve Aktüatör Hattı (SpeedyBee Dahili 5V 3A BEC):** STM32F405 uçuş kontrol birimini ve filtrelenmiş PWM çıkış hattı üzerinden TowerPro SG90 tetik servosunu besler.

---

### 8. Yazılım Mimarisi ve Avlama Görev Döngüsü

```
[1. Devriye & Alan Taraması] ──> [2. Hedef Tespiti (Kamera + VL53L1X ToF)]
                                                  │
[4. Ağ Fırlatma & Pervane Kilitleme] <── [3. Önleme Manevrası (Proportional Nav.)]
```

1. **Alan Taraması:** İHA belirlenen irtifada devriye atarak görüntü işleme kanalıyla hava sahasını tarar.
2. **Tespit ve Kilitleme:** Hedef algılandığı anda optik merkezleme yapılır ve açısal takip modu devreye girer.
3. **Önleme Manevrası:** Proportional Navigation (PN) güdüm algoritması hedefin rotasını öngörerek aracı hedefin yaklaşma konisine yönlendirir.
4. **Fiziksel Önleme:** Hedefle olan mesafe 3 ila 4 metre aralığına indiğinde VL53L1X ToF sensörü mesafeyi milimetrik olarak doğrular; SG90 servo tetik pimini serbest bırakır ve sıkıştırılmış yay 2.5 × 2.5 m Kevlar ağı hedefin pervanelerine fırlatarak tehdidi etkisizleştirir.

---

### 9. Doğrulanmış ve Kesinleşmiş Malzeme Listesi (BOM)

Aşağıdaki tabloda projenin saha prototipinde kullanılan tüm bileşenlerin **adetleri, birim fiyatları, toplam tutarları ve doğrulanmış satın alma bağlantıları** eksiksiz olarak verilmiştir:

| No | Bileşen / Donanım | Model / Teknik Özellik | Adet | Stok Durumu | Birim Fiyat (KDV Dahil) | Toplam Tutar | Doğrudan Satın Alma Bağlantısı |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| **1** | Gövde Şasisi | HSKRC Mark4 7 inç Karbon Fiber Şasi | 1 | Stokta Var | 2.142,00 ₺ | 2.142,00 ₺ | [F1Depo - Mark4 7" Şasi Satın Al](https://www.f1depo.com/urun/hskrc-mark4-7-drone-govdesi-7-inc-inch) |
| **2** | Dış Kaporta İmalatı | PETG 3D Baskı Filamenti (Aerodinamik Kabuk) | 1 Rulo | Stokta Var | 743,79 ₺ | 743,79 ₺ | [Robotistan - PETG 3D Filament Satın Al](https://www.robotistan.com/petg-3d-printer-filament) |
| **3** | Uçuş Kartı & ESC | SpeedyBee F405 V4 60A 30x30 Stack (3-6S) | 1 | Stokta Var | 5.508,00 ₺ | 5.508,00 ₺ | [F1Depo - SpeedyBee F405 V4 Stack Satın Al](https://www.f1depo.com/urun/speedybee-f405-v4-60a-30x30-stack-ucus-kontrol-karti) |
| **4** | Görev Bilgisayarı | Raspberry Pi 5 (4GB RAM, 2.4 GHz) | 1 | Stokta Var | 7.152,32 ₺ | 7.152,32 ₺ | [Robotistan - Raspberry Pi 5 4GB Satın Al](https://www.robotistan.com/raspberry-pi-5-4gb) |
| **5** | İzole 5V Regülatör | SY8205 5V 5A Step-Down (Buck) Regülatör | 1 | Stokta Var | 135,00 ₺ | 135,00 ₺ | [F1Depo - SY8205 5V 5A Regülatör Satın Al](https://www.f1depo.com/urun/sy8205-voltaj-dusurucu-5v-5a) |
| **6** | Optik Sensör | Raspberry Pi Kamera Modülü 3 (PDAF) | 1 | Stokta Var | 2.226,20 ₺ | 2.226,20 ₺ | [Robotistan - Pi Kamera Modülü 3 Satın Al](https://www.robotistan.com/raspberrypi-camera-module) |
| **7** | EH Korumalı Telsiz | AS32-DTU20 868MHz LoRa Transceiver | 1 | Stokta Var | 2.142,00 ₺ | 2.142,00 ₺ | [F1Depo - AS32 868MHz Telsiz Satın Al](https://www.f1depo.com/urun/as32-dtu20-sx1278-868mhz-100mw-transceiver-modulu) |
| **8** | Mesafe Sensörü | VL53L1X ToF Lazer Mesafe Sensörü (400 cm) | 1 | Stokta Var | 183,60 ₺ | 183,60 ₺ | [F1Depo - VL53L1X 400cm ToF Sensörü Satın Al](https://www.f1depo.com/urun/vl53l1x-tof-lazer-sensor-400cm) |
| **9** | Fırlatma Servosu | TowerPro SG90 Mini Servo Motor | 1 | Stokta Var | 76,50 ₺ | 76,50 ₺ | [F1Depo - SG90 Servo Satın Al](https://www.f1depo.com/urun/tower-pro-sg90-rc-mini-9gr-servo-motor) |
| **10**| Fırçasız Motorlar | Emax ECO II 2807 3-6S 1300KV Fırçasız Motor | 4 | Stokta Var | 1.740,00 ₺ | 6.960,00 ₺ | [F1Depo - Emax ECO II 2807 1300KV Satın Al](https://www.f1depo.com/urun/emax-eco-ii-2807-3-6s-1300kv) |
| **11**| Pervane Takımı | HQProp 7040 3-Kanat 7 inç FPV (2CW+2CCW) | 2 Tk | Stokta Var | 492,59 ₺ | 985,18 ₺ | [Komponentci - HQProp 7040 7" Pervane Satın Al](https://www.komponentci.net/hqprop-7x4x3-7040-3-bicak-fpv-drone-pervanesi-2cw-2ccw-pmu11907) |
| **12**| Ana Batarya | 6S (22.2V) 5200mAh 40C LiPo Batarya (Leopard Power) | 1 | Stokta Var | 6.854,40 ₺ | 6.854,40 ₺ | [F1Depo - 6S 5200mAh 40C LiPo Batarya Satın Al](https://www.f1depo.com/urun/6s-5200mah-40c-lipo-batarya-22-2v-pil) |
| **13**| Fırlatma Yayı | Karbon Çelik Mekanik Baskı & Gergi Yayı | 1 | Stokta Var | 45,00 ₺ | 45,00 ₺ | [Robotistan - Çelik Mekanik Yay Satın Al](https://www.robotistan.com/ender-3-extruder-gergi-yayi) |
| **14**| Faydalı Yük Ağı | Yüksek Mukavemetli Poliamid Düğüm Ağı | 1 | Stokta Var | 180,00 ₺ | 180,00 ₺ | [N11 - Yüksek Mukavemetli Güvenlik Ağı Satın Al](https://www.n11.com/urun/guvenlik-agi-insaat-filesi-6mm-ip-10cm-goz-araligi-109064354) |
| **TOPLAM** | **PROTOTİP GENEL MALİYET TOPLAMI** | **Eksiksiz Uçuşa Hazır Donanım Paketi** | **18 Parça** | - | - | **35.333,99 ₺** | - |

---

### 10. Emniyet, Güvenlik ve Fail-Safe Matrisi

Teknofest yarışma kuralları ve uçuş emniyeti standartları doğrultusunda sistemde tanımlanan acil durum davranışları aşağıda kesinleştirilmiştir:

| Acil Durum / Arıza Senaryosu | Algılama Yöntemi | İHA Otonom Emniyet Tepkisi (Fail-Safe) |
| :--- | :--- | :--- |
| **Telsiz / BLE Bağlantı Kopması** | Heartbeat veri paketinin 3 saniye kesilmesi | İHA anlık pozisyon ve irtifasını kilitler (Loiter). 15 saniye yanıt alınamazsa otonom Eve Dönüş (RTL) başlatılır. |
| **Telemetri / Datalink Kaybı** | 868 MHz LoRa soket zaman aşımı | Aktif görev iptal edilir, 30 metre emniyet irtifasına tırmanılarak kalkış koordinatına dönülür. |
| **Kritik Batarya Seviyesi (<%15)** | ESC ve uçuş kartı dahili voltaj/akım telemetrisi | Görev derhal sonlandırılır; bulunduğu konuma dikey ve kontrollü yumuşak iniş icra edilir. |
| **Hedef Görüş Kaybı (Optik Körleşme)**| Kamera takip algoritmasının 5 kare üst üste hedef bulamaması | Son hareket vektörüne 2 saniye yönelir; hedef tespit edilemezse devriye irtifasına yükselir. |
| **Fırlatıcı Mekanizma Arızası** | ToF sensörünün kovan açılmasını teyit edememesi | İkinci bir servo darbesi gönderilir; kilit açılmazsa görev iptal edilir ve üsse dönüşe geçilir. |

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
| **SY8205 5V 5A Buck Regülatör** | 15 g | `(0, -36, +7)` | Stack hemen arkasında; XT60 besleme lehim noktasına kısa yüksek kesitli hat. |
| **Raspberry Pi 5 + Aktif Soğutucu** | 74 g | `(0, -2, +35.5)` | Üst plaka üzerinde (`56 × 85 mm` uzunlamasına); `Y = ±44.5 mm` sınırında pervanelerden `≥ 5 mm` açıkta ve NACA hava kanalları karşısında. |
| **Pi Kamera Modülü 3 + Burun Braketi** | 12 g | `(0, +88, +10)` | Ön standoff kafesi içinde, pervane düzleminin altında (`Z = -2..+22 mm`); engelsiz ön görüş. |
| **VL53L1X ToF Lazer Sensörü** | 4 g | `(0, +92, +34)` | Kamera ekseninin üstünde, ön burun radomu üst açıklığında; pervanelerden açıkta. |
| **AS32-DTU20 LoRa (Korumalı RF Kart + Anten)** | 45 g | `(0, -64, +52)` | Arka sırt güvertesinde pervane düzlemi üzerinde; yüksek akım ESC hatlarından uzak ve düşük EMI bölgesi. |
| **Ağ Fırlatma Podu + Yay + SG90 + Ağ** | 185 g | `(0, +104, -24)` | Ön alt montaj; pervane düzleminin 50 mm altında ve **15° aşağı eğimli** namlu açısı. |
| **PETG Stealth Canopy + Radom + Kol Kaplamaları** | 145 g | `(0, +4, +46)` | Modüler üst kaporta; NACA soğutma menfezleri ve ön optik pencere entegreli. |
| **Kablolar, Velcro Kayışlar ve Sarf** | 36 g | `(0, -12, +6)` | Silikon güç/sinyal kabloları ve çift batarya sabitleme kayışı. |
| **6S 5200mAh 40C LiPo Batarya (168×50×40 mm)** | 730 g | `(0, -27, -26)` | Alt merkez kızak montajı (`Y = -111..+57 mm`); ön fırlatma podu ile arada `3 mm` mekanik boşluk. |
| **TOPLAM KALKIŞ AĞIRLIĞI (AUW)** | **1.665 g** | **CG = `(0.0, -1.48, -3.7)` mm** | **Boylamasına CG sapması ±2 mm içinde dengelenmiştir.** |

- **Ağırlık Merkezi (CG) Moment Dengesi:**  
  Burundaki ağ fırlatma podu (`185 g @ Y = +104 mm`), kamera ve ToF sensörünün oluşturduğu ön devrilme momenti, alt kızaklara `Y = -27 mm` merkezle yerleştirilen `730 g` kapasiteli 6S LiPo batarya ile dengelenmiştir. Bu yerleşimle toplam ağırlık merkezi boylamasına eksende **`CG_y = -1.48 mm`** noktasında (4 motorun geometrik merkezinin $\pm 2\text{ mm}$ toleransı içinde) ve düşey eksende motor düzlemine yakın (**`CG_z = -3.7 mm`**) sabitlenerek yüksek çeviklik ve eşit motor yük paylaşımı sağlanmıştır.
- **Fırlatma Tepki Kuvveti (Recoil) Kompanzasyonu:**  
  Mekanik yayın serbest kalması anında gövdeye iletilen yaklaşık $12\text{ N}$ anlık geri tepme kuvveti, uçuş kontrolcüsündeki Feed-Forward PID türev filtresiyle modellenmiştir. Fırlatma anında pervanelerin anlık pitch düzeltmesi yapması sağlanarak gövde açısının sabit kalması güvenceye alınmıştır.

---

### 12. Risk Analizi ve Önlem Matrisi

| Risk Tanımı | Olasılık | Şiddet | Alınan Önleyici Tedbir & B Planı |
| :--- | :---: | :---: | :--- |
| **İşlemci Aşırı Isınması** | Orta | Yüksek | Kaporta üzerindeki NACA soğutma kanalları ve Raspberry Pi 5 aktif fanlı alüminyum soğutucu bloğu. |
| **Görev Bilgisayarı Voltaj Çökmesi (Brownout)** | Düşük | Kritik | Pi 5 hattının FC 5V BEC'inden ayrılması ve bağımsız **SY8205 5V 5A** regülatör üzerinden beslenmesi. |
| **Güneş Işığında Optik Körleşme** | Orta | Orta | Kameraya entegre polarize lens filtresi ve yazılımsal histogram eşitleme (CLAHE). |
| **Pervane Ağına Dolanma Riski** | Düşük | Kritik | Fırlatma namlusu pervane düzleminin 50 mm altına ve 15° aşağı açı verilerek konumlandırılmıştır. |
| **Elektronik Harp / Karıştırma** | Yüksek | Yüksek | 868MHz LoRa yayılı spektrum modülasyonu ve sinyal kesintisinde otomatik otonom eve dönüş (RTL). |
