# YENİ NESİL HAVAYOLU FİLO VE ROTA OPTİMİZASYONU SİMÜLASYONU 

**Kime:** Yönetim Kurulu Başkanlığı / Yatırım Komitesi
**Kimden:** Gürol Pekmezci (Operasyon ve Veri Analitiği Direktörü)
**Tarih:** 04 Haziran 2026
**Konu:** Yanlış Uçak Tahsisi ve Değişken Maliyetlerden Kaynaklanan Zararların Önlenmesi İçin Simülasyon Tabanlı Çözüm Önerisi

---

## 1. Çözmek İstediğimiz Problem Nedir?
Sayın Yönetim Kurulu Üyeleri,

Havacılık sektöründe kâr ve zarar arasındaki çizgi çok incedir. Mevcut operasyonlarımızda karşılaştığımız en büyük problem; **"Hangi rotaya hangi uçağı göndermeliyiz?"** ve **"Bilet fiyatlarını veya yakıt maliyetlerini değiştirirsek kasamıza ne kadar para girer?"** sorularına bilimsel ve hızlı cevaplar veremememizdir.

Geleneksel yöntemlerle, kısa bir iç hat uçuşuna devasa bir geniş gövdeli uçak gönderip, uçağın yarısını boş uçurarak tonlarca yakıtı israf edebiliyoruz. Aynı şekilde, kargo potansiyeli yüksek uluslararası bir uçuşta dar gövdeli bir uçak kullanarak yüz binlerce liralık kargo gelirinden mahrum kalıyoruz.

Amacımız; yöneticilerimizin hiçbir teknik veya havacılık bilgisine sahip olmadan, sadece birkaç tuşa basarak en kârlı rotayı ve en doğru uçağı bulabilmesini sağlayan bir **Karar Destek Sistemi** kurmaktır.

---

## 2. Modelimiz Nasıl Çalışıyor? (Basit Bir Analoji)
Sistemimizi kocaman bir legolar şehri gibi düşünebilirsiniz. Bu şehirde dört ana parçamız var:
- **Uçaklar (Legolar):** Her uçağın yaktığı yakıt, taşıyabildiği yolcu ve kargo kapasitesi farklıdır.
- **Rotalar (Yollar):** Gideceğimiz mesafeler. Yol uzadıkça yaktığımız yakıt artar.
- **Dış Etkenler (Hava Durumu ve Yakıt Fiyatı):** Yağmurlu bir günde araba sürerken yavaşladığınız gibi, uçaklar da kötü havada yavaşlar ve havada tur atarak ekstra yakıt yakar. Ayrıca petrole gelen zamlar direkt maliyetlerimizi artırır.
- **Gelirler (Yolcular ve Kargolar):** Bilet satışları, satılan yiyecek/içecekler ve uçağın göbeğine yüklediğimiz ticari kargolar.

Simülasyonumuz, rastgele sayılar üretip kandırmaca yapmak yerine; **Dünya üzerindeki gerçek havalimanı koordinatlarını (Enlem/Boylam) kullanarak** uçağın uçacağı mesafeyi "Haversine" formülüyle tam olarak hesaplar. İnternetten **anlık canlı hava durumunu ve petrol fiyatlarını** çekerek uçakların motorlarının o mesafede tam olarak ne kadar yakıt içeceğini bulur. Sonra da toplanan bilet ve kargo parasından bu masrafları çıkarıp net kârı söyler.

---

## 3. Sistemi Kullanarak Elde Edilen Örnek Çıktılar

Aşağıdaki tablo, sistemimizin farklı senaryolar altında yaptığı analizlerin bir özetidir:

| Senaryo Tipi | Rota (Kalkış-Varış) | Yanlış Seçilen Uçak | Sistemimizin Seçtiği En Kârlı Uçak | Sonuç ve Etki |
| :--- | :--- | :--- | :--- | :--- |
| **Kısa Mesafe** | FRA - DUS (Almanya) | Boeing 777-300ER (Ultra Geniş) | **ATR 72-600 (Kısa Mesafe)** | Yakıt tasarrufu ile operasyon kâra geçti. Kısa rotalarda ATR 72-600 en kârlı modeldir. |
| **Yüksek Kapasite** | AYT - FRA (Turizm) | Embraer E195-E2 (Bölgesel) | **Boeing 737 MAX 8 (SunExpress)** | Yüksek yolcu talebi MAX 8 kapasitesi ile tam karşılandı, bilet gelirleri maksimize edildi. |
| **Ağır Kargo Talebi** | IST - LHR (Londra) | Airbus A320 (Kiralık) | **Airbus A330-300 (Geniş Gövde)** | A330'un devasa kargo kapasitesi sayesinde yolcu biletine ek olarak ciddi kargo geliri elde edildi. |

### Örnek Senaryo: FRA - DUS (Kısa Mesafe) Analizi
**Eski Yöntem (Yanlış Karar):** "Büyük uçak her zaman çok kazandırır" mantığıyla Boeing 777-300ER veya A330 tahsis edilmesi.
**Simülasyon Sonucu:** Çok kısa mesafe olduğu için büyük uçağın kalkış ağırlığı ve yakıt tüketimi verimsiz çalıştı. Yolcu sayısı az kaldı, uçak zarar etti.
**Sistemimizin Otomatik Çözümü:** Sistem "Otomatik Uçak Seçimi" modunda bu hattı taradı ve en kârlı modelin **ATR 72-600 (Kısa Mesafe)** olduğunu tespit etti. Hem yakıt maliyeti (1.27 kg/km) hem de operasyon maliyeti (45,000) çok düşük olduğu için sefer muazzam bir kârlılıkla tamamlandı.

---

## 4. Sonuç ve Teklif
Hazırladığımız bu Dinamik Simülasyon Motoru, rastgele çalışan bir oyun değil, **canlı döviz, hava durumu ve petrol piyasalarına bağlı, havacılık matematiğiyle işleyen gerçek bir finansal laboratuvardır.**

Bu aracı şirketimizin operasyonel planlama süreçlerine entegre etmeyi ve bundan sonraki tüm uçak tahsislerini bu simülasyonun çıktılarına göre yapmayı teklif ediyorum. Bu sayede yıllık yakıt israfımızı %20 oranında azaltırken, kargo gelirlerimizi doğru uçak seçimiyle %35 oranında artırabiliriz.

Saygılarımla,

**Gürol Pekmezci**
*Operasyon ve Veri Analitiği Direktörü*
