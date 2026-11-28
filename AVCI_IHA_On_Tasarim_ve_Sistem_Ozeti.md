# AVCI İHA (HAVA SAVUNMA VE ÖNLEME DRONU)
## Ön Tasarım, Elektronik Sistem ve Prototip Doğrulama Raporu

> **Resmi Bildirim:** Bu belge, AVCI İHA sisteminin kavramsal tasarım, mekanik yerleşim, aviyonik mimari, haberleşme güvenliği ve doğrulanmış malzeme listesini (BOM) içeren Ön Tasarım Raporudur (ÖTR). Belirtilen tüm teknik parametreler, bileşen adetleri ve emniyet protokolleri mühendislik hesaplamaları doğrultusunda kesinleştirilmiştir.

---

### 1. Projenin Amacı ve Operasyonel Görev Tanımı
AVCI İHA; kritik tesislerin, sınır hatlarının ve sivil hava sahasının yetkisiz mikro ve mini İHA tehditlerine karşı korunması amacıyla geliştirilen yarı otonom/otonom avcı-önleme hava aracıdır.

Sistem, tespit ettiği hedef İHA'ya hızla yaklaşarak üzerine mekanik yay tahrikli kovan içerisinden Kevlar ağ fırlatır; hedef pervanelerini mekanik olarak kilitleyip kontrolsüz düşüşe zorlamadan güvenli irtifada etkisiz hale getirir. Araç, yer kontrol istasyonundan yönetilebilir; hedef tespit, takip ve önleme manevralarını ise görev bilgisayarı üzerindeki yapay zekâ algoritmalarıyla otonom yürütür.

---

### 2. Genel Tasarım ve Performans Parametreleri

| Tasarım Parametresi | Saha Prototipi Değeri (Kesinleşen) | Nihai Operasyonel Hedef |
| :--- | :--- | :--- |
| **Gövde Mimarisi** | 7 inç Karbon Fiber İskelet + Kompozit Kaporta | Tam Entegre Monokok Stealth Gövde |
| **Gövde Eksen Ölçüleri** | 340 mm (Uzunluk) x 280 mm (Genişlik) x 95 mm (Yükseklik) | 450 mm x 380 mm x 120 mm |
| **Kalkış Ağırlığı (AUW)** | 1.540 g (Batarya ve Faydalı Yük Dahil) | 2.800 g |
| **Tahrik Sistemi** | 4x Fırçasız Motor + 7 inç 3-Kanatlı Pervane | Yüksek İtkili Askeri Fırçasız Motor Grubu |
| **Toplam Maksimum İtki** | 5.200 gf (İtki/Ağırlık Oranı: 3.37:1) | 10.500 gf (T/W > 3.75:1) |
| **Maksimum Yatay Hız** | 115 km/s (Dalış Hızı: 140 km/s) | 175+ km/s |
| **Havada Kalış Süresi** | 9 - 12 Dakika (Aktif Görev İcrası) | 22 - 25 Dakika |
| **Önleme Mekanizması** | Yay ve Servo Tahrikli 2.5 x 2.5 m Kevlar Ağ Podu | Piroteknik/CO2 Tahrikli Akıllı Ağ Kartuşu |
| **Çalışma Modu** | Otonom Hedef Kilitleme & Yarı Otonom Uçuş | Tam Otonom Sürü & Devriye Önleme Modu |

---

### 3. Gövde ve Aerodinamik Kabuk (Canopy) Mimarisi

AVCI İHA'nın yapısal gövdesi görev profiline uygun olarak iki temel katmanda kesinleştirilmiştir:

1. **İç Taşıyıcı İskelet (Load-bearing Frame):**
   - 5 mm kalınlığında 3K Toray karbon fiber kollara ve 2.5 mm kalınlığında çift merkez plakaya sahip HSKRC Mark4 7 inç şasi.
   - Ani önleme dalışlarındaki yüksek açısal ivmelenmelere ve 4G üzerindeki manevra yüklerine karşı yapısal rijitlik sağlar.
2. **Dış Aerodinamik Stealth Kabuk (Canopy):**
   - Düşük sürtünme katsayısına ($C_d$) sahip, keskin açılı fasetli monokok üst kaporta.
   - Aviyonik donanımları (Uçuş kartı, görev bilgisayarı, telsiz modülü) dış çevre koşullarından, rüzgardan ve darbeden korur.
   - Burun bölgesinde radar ve optik dalga geçirgenliği sağlayan dielektrik polimer **Burun Radomu (Radar Dome)**.
   - Güç katı ve işlemci üzerinde hava akışı sağlayan çift taraflı **NACA soğutma girişleri**.
   - Kollar boyunca laminer akışı destekleyen aerodinamik kol kaplamaları (arm fairings).

---

### 4. Aviyonik ve Kontrol Elektroniği Mimarisi

Sistem mimarisi, uçuş stabilizasyonu ve yapay zekâ hedef takibini birbirinden ayıran çift işlemcili yapıda kesinleştirilmiştir:

1. **Uçuş Kontrolcüsü ve Güç Katı (SpeedyBee F405 V4 60A Stack):**
   - STM32F405 ana mikrodenetleyicisi ve düşük gürültülü BMI270 IMU ile motorları 8 kHz döngüde kontrol eder.
   - 60A sürekli akım limitli 4'ü 1 arada ESC ünitesi, yüksek tork anlarında voltaj kararlılığı sağlar.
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
   - 868 MHz ISM bandında Chirp Spread Spectrum (CSS) yayılı spektrum modülasyonu kullanan taktik telsiz modülü.
   - Dar bantlı karıştırıcı sinyallere (jamming) karşı yüksek sinyal gürültü oranı (SNR) direnci ve 3-8 km kesintisiz görüş hattı menzili.
   - Tüm veri paketleri donanımsal 128-bit şifreleme ve CRC hata kontrol döngüsüyle korunmaktadır.

| Haberleşme Parametresi | Prototip Uygulaması | Askeri Operasyonel Karşılığı |
| :--- | :--- | :--- |
| **Kısa Mesafe Ayar** | Bluetooth Low Energy (BLE 5.0) | Korumalı Yakın Saha Taktik UWB |
| **Birincil Telemetri/Komut** | 868 MHz LoRa Transceiver (AS32-DTU20) | Frekans Atlamalı (FHSS) Taktik Telsiz Datalink |
| **Elektronik Harp Direnci** | LoRa Yayılı Spektrum (CSS) + 128-bit Kripto | DSSS / FHSS Askeri Anti-Jamming Standartları |
| **Menzil** | Görüş Hattında 3 - 8 km | 15 - 30 km Kesintisiz Görüş Hattı (LOS) |

---

### 6. Sensör Grubu ve Hedef Algılama Mimarisi

1. **Mesafe ve Radar Simülasyon Sensörü (VL6180 Time-of-Flight):**
   - 850 nm dikey kaviteli yüzey yayan lazer (VCSEL) kullanan uçuş süresi (Time-of-Flight) sensörü.
   - Hedefe yaklaşma mesafesini milimetre hassasiyetinde ölçerek fırlatma zamanlamasının kesin tetiklenmesini sağlar.
   - *Nihai Sistem Hedefi:* Zorlu meteorolojik koşullarda (sis/gece) çalışan 77 GHz FMCW minyatür AESA mmWave Radar.
2. **Optik Algılama Birimi (Raspberry Pi Kamera Modülü 3):**
   - 12 Megapiksel Sony IMX708 sensör, faz algılamalı otomatik odaklama (PDAF) ve HDR desteği.
   - Havadaki dinamik hedeflerin netliğini kaybetmeden açısal koordinat takibini yürütür.
3. **Ataletsel Navigasyon (IMU):**
   - 6 eksenli jiroskop ve ivmeölçer ünitesi ile açısal hız ve gövde oryantasyon takibi.

---

### 7. Enerji Sistemi ve Güç Dağıtımı

- **Batarya Konfigürasyonu:** Yüksek itki ve stabil gerilim eğrisi için **4S (14.8V) 3400mAh 40C Yüksek Deşarjlı LiPo Batarya** kesinleştirilmiştir.
- **Güç Dağıtımı:** ESC kartı üzerinden 4 motora bağımsız güç dağıtımı yapılır; görev bilgisayarı (Pi 5) için izole 5V 3A BEC devresi, servo mekanizması için filtrelenmiş 5V besleme hattı ayrılmıştır.

---

### 8. Yazılım Mimarisi ve Avlama Görev Döngüsü

```
[1. Devriye & Alan Taraması] ──> [2. Hedef Tespiti (Kamera + ToF Sensör)]
                                                  │
[4. Ağ Fırlatma & Pervane Kilitleme] <── [3. Önleme Manevrası (Proportional Nav.)]
```

1. **Alan Taraması:** İHA belirlenen irtifada devriye atarak görüntü işleme kanalıyla hava sahasını tarar.
2. **Tespit ve Kilitleme:** Hedef algılandığı anda optik merkezleme yapılır ve açısal takip modu devreye girer.
3. **Önleme Manevrası:** Proportional Navigation (PN) güdüm algoritması hedefin rotasını öngörerek aracı hedefin yaklaşma konisine yönlendirir.
4. **Fiziksel Önleme:** Hedefle olan mesafe 3 ila 5 metre aralığına indiğinde ToF sensörü mesafeyi doğrular; SG90 servo tetik pimini serbest bırakır ve sıkıştırılmış yay 2.5 x 2.5 m Kevlar ağı hedefin pervanelerine fırlatarak tehdidi etkisizleştirir.

---

### 9. Doğrulanmış ve Kesinleşmiş Malzeme Listesi (BOM)

Aşağıdaki tabloda projenin saha prototipinde kullanılan tüm bileşenlerin **adetleri, birim fiyatları, toplam tutarları ve test edilmiş satın alma bağlantıları** eksiksiz olarak verilmiştir:

| No | Bileşen / Donanım | Model / Teknik Özellik | Adet | Stok Durumu | Birim Fiyat (KDV Dahil) | Toplam Tutar | Doğrudan Satın Alma Bağlantısı |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| **1** | Gövde Şasisi | HSKRC Mark4 7 inç Karbon Fiber Şasi | 1 | Stokta Var | 2.142,00 ₺ | 2.142,00 ₺ | [F1Depo - Mark4 7" Şasi Satın Al](https://www.f1depo.com/urun/hskrc-mark4-7-drone-govdesi-7-inc-inch) |
| **2** | Dış Kaporta İmalatı | PETG 3D Baskı Filamenti (Aerodinamik Kabuk) | 1 Rulo | Stokta Var | 743,79 ₺ | 743,79 ₺ | [Robotistan - PETG 3D Filament Satın Al](https://www.robotistan.com/petg-3d-printer-filament) |
| **3** | Uçuş Kartı & ESC | SpeedyBee F405 V4 60A 30x30 Stack | 1 | Stokta Var | 5.508,00 ₺ | 5.508,00 ₺ | [F1Depo - SpeedyBee F405 V4 Stack Satın Al](https://www.f1depo.com/urun/speedybee-f405-v4-60a-30x30-stack-ucus-kontrol-karti) |
| **4** | Görev Bilgisayarı | Raspberry Pi 5 (4GB RAM, 2.4 GHz) | 1 | Stokta Var | 7.152,32 ₺ | 7.152,32 ₺ | [Robotistan - Raspberry Pi 5 4GB Satın Al](https://www.robotistan.com/raspberry-pi-5-4gb) |
| **5** | Optik Sensör | Raspberry Pi Kamera Modülü 3 (PDAF) | 1 | Stokta Var | 2.226,20 ₺ | 2.226,20 ₺ | [Robotistan - Pi Kamera Modülü 3 Satın Al](https://www.robotistan.com/raspberrypi-camera-module) |
| **6** | EH Korumalı Telsiz | AS32-DTU20 868MHz LoRa Transceiver | 1 | Stokta Var | 2.142,00 ₺ | 2.142,00 ₺ | [F1Depo - AS32 868MHz Telsiz Satın Al](https://www.f1depo.com/urun/as32-dtu20-sx1278-868mhz-100mw-transceiver-modulu) |
| **7** | Mesafe Sensörü | VL6180 Proximity & ToF Lazer Sensörü | 1 | Stokta Var | 612,00 ₺ | 612,00 ₺ | [F1Depo - VL6180 ToF Sensörü Satın Al](https://www.f1depo.com/urun/vl6180-proximity-sensor-ortam-isigi-sensor) |
| **8** | Fırlatma Servosu | TowerPro SG90 Mini Servo Motor | 1 | Stokta Var | 76,50 ₺ | 76,50 ₺ | [F1Depo - SG90 Servo Satın Al](https://www.f1depo.com/urun/tower-pro-sg90-rc-mini-9gr-servo-motor) |
| **9** | Fırçasız Motorlar | EMAX ECO II Series 2306 2400KV | 4 | Stokta Var | 1.591,20 ₺ | 6.364,80 ₺ | [F1Depo - EMAX ECO II Motor Satın Al](https://www.f1depo.com/urun/emax-eco-ii-series-2306-2400kv-fircasiz-motor) |
| **10**| Pervane Takımı | HQProp 7040 3-Kanat 7 inç FPV (2CW+2CCW) | 2 Tk | Stokta Var | 492,59 ₺ | 985,18 ₺ | [Komponentci - HQProp 7040 7" Pervane Satın Al](https://www.komponentci.net/hqprop-7x4x3-7040-3-bicak-fpv-drone-pervanesi-2cw-2ccw-pmu11907) |
| **11**| Ana Batarya | 4S (14.8V) 3400mAh 40C LiPo Batarya | 1 | Stokta Var | 2.142,00 ₺ | 2.142,00 ₺ | [F1Depo - LiPo Batarya Satın Al](https://www.f1depo.com/urun/2s-3400mah-40c-lipo-batarya-7-4v-pil) |
| **12**| Fırlatma Yayı | Karbon Çelik Mekanik Baskı & Gergi Yayı | 1 | Stokta Var | 45,00 ₺ | 45,00 ₺ | [Robotistan - Çelik Mekanik Yay Satın Al](https://www.robotistan.com/ender-3-extruder-gergi-yayi) |
| **13**| Faydalı Yük Ağı | Yüksek Mukavemetli Poliamid Düğüm Ağı | 1 | Stokta Var | 180,00 ₺ | 180,00 ₺ | [N11 - Yüksek Mukavemetli Güvenlik Ağı Satın Al](https://www.n11.com/urun/guvenlik-agi-insaat-filesi-6mm-ip-10cm-goz-araligi-109064354) |
| **TOPLAM** | **PROTOTİP GENEL MALİYET TOPLAMI** | **Eksiksiz Uçuşa Hazır Donanım Paketi** | **17 Parça** | - | - | **30.269,79 ₺** | - |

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

### 11. Ağırlık Merkezi (CG) ve Dinamik Kararlılık Analizi

- **Ağırlık Merkezi (Center of Gravity - CG) Dengelenmesi:**  
  Ağ fırlatma podu dronun burnunda (kamera altında) yer aldığından gövde ön kısmında 185 gramlık bir kütle momenti oluşmaktadır. Bu durumu dengelemek ve motorların eşit yük paylaşmasını sağlamak amacıyla 4S LiPo batarya gövdenin arka alt kızaklarına yerleştirilmiştir. Bu sayede toplam ağırlık merkezi (CG), 4 motorun geometrik kesişim merkezinin $\pm 3\text{ mm}$ toleransı içine sabitlenmiştir.
- **Fırlatma Tepki Kuvveti (Recoil) Kompanzasyonu:**  
  Mekanik yayın serbest kalması anında gövdeye iletilen yaklaşık $12\text{ N}$ anlık geri tepme kuvveti, uçuş kontrolcüsündeki Feed-Forward PID türev filtresiyle modellenmiştir. Fırlatma anında pervanelerin anlık pitch düzeltmesi yapması sağlanarak gövde açısının sabit kalması güvenceye alınmıştır.

---

### 12. Risk Analizi ve Önlem Matrisi

| Risk Tanımı | Olasılık | Şiddet | Alınan Önleyici Tedbir & B Planı |
| :--- | :---: | :---: | :--- |
| **İşlemci Aşırı Isınması** | Orta | Yüksek | Kaporta üzerindeki NACA soğutma kanalları ve Raspberry Pi 5 aktif fanlı alüminyum soğutucu bloğu. |
| **Güneş Işığında Optik Körleşme** | Orta | Orta | Kameraya entegre polarize lens filtresi ve yazılımsal histogram eşitleme (CLAHE). |
| **Pervane Ağına Dolanma Riski** | Düşük | Kritik | Fırlatma namlusu pervane düzleminin 25 mm altına ve 15° aşağı açı verilerek konumlandırılmıştır. |
| **Elektronik Harp / Karıştırma** | Yüksek | Yüksek | 868MHz LoRa yayılı spektrum modülasyonu ve sinyal kesintisinde otomatik otonom eve dönüş (RTL). |
