# HDE'nin 0/1 Knapsack Probleminden Oransal Bozulmalı Tek Makine İş Sıralamasına Uyarlanması

| Öğrenci bilgisi | Değer |
|---|---|
| Ad Soyad | Hacı Kerem Mermer |
| Öğrenci Numarası | 23118080769 |
| Üniversite | Gazi Üniversitesi |
| Bölüm | Bilgisayar Mühendisliği |
| Sınıf | 3. Sınıf |
| Ders | Sezgisel Optimizasyon Algoritmaları |

## Öz

Bu çalışma, hibrit diferansiyel evrim (HDE) yaklaşımının iki ayrık optimizasyon problemindeki kullanımını inceler. İlk aşamada, Abdel-Basset ve diğerlerinin HDE yöntemi açıklanan uygulama varsayımlarıyla Python'da yeniden gerçekleştirilmiştir. On iki gerçek knapsack benchmarkında 20'şer koşu ve 50.000 amaç fonksiyonu değerlendirmesi kullanılmıştır. Kayıtlı 240 koşunun 218'i kesin optimuma ulaşmıştır. İkinci aşamada yöntem, Lv ve diğerlerinin hazır olma zamanlı ve oransal bozulmalı tek makine problemine aktarılmıştır. Sürekli anahtarların sıralanmasıyla geçerli iş permütasyonları elde edilmiştir. Otuz sentetik örnekte temel HDE, UB, NEH ve SA karşılaştırılmıştır. Küçük örnekler kesin taramayla doğrulanırken büyük örnekler için en iyi bilinen değer (BKS) kullanılmıştır. Temel HDE büyük boyutlarda SA ve NEH'nin gerisinde kalmıştır. Bu davranışı incelemek için yalnız yerel ekleme operatörünü değiştiren ayrı bir HDE_Y varyantı tanımlanmıştır. Kaynak belirsizlikleri, veri türleri, tamamlanmış deneyler ve yeniden üretim sınırları ayrı gösterilmiştir. Çalışma, özgün yazar uygulamasının birebir yeniden üretildiği veya herhangi bir yöntemin bütün problem ailesinde üstün olduğu iddiasını taşımaz.

Eşleştirilmiş 150 tohum çiftinde HDE_Y, 63 daha iyi, 67 eşit ve 20 daha kötü sonuç vermiştir. Otuz ve kırk işte ortalama BKS sapması sırasıyla %14.8553'ten %13.8241'e ve %35.2058'den %32.5715'e düşmüştür. On beş işte ortalama kötüleşmiş, büyük örneklerde SA ve NEH üstünlüğü sürmüştür. Bu sınırlı kazanç bağımsız test veya istatistiksel üstünlük kanıtı değildir.

**Anahtar kelimeler:** Sezgisel optimizasyon, diferansiyel evrim, HDE, 0/1 knapsack, tek makine çizelgeleme, oransal bozulma, tekrarlanabilir deney.

## 1. Giriş

Bir optimizasyon yöntemini başka probleme aktarmak, amaç fonksiyonunu değiştirmekten daha fazlasını gerektirir. Çözümün temsili, uygunluk koşulları ve yerel aramanın etkisi de değişir. Bu projede aynı sürekli DE çekirdeğinin ikili eşya seçimi ve iş permütasyonu üzerinde nasıl davrandığı incelenmiştir.

Amaçlar, ilk makaledeki HDE bileşenlerini anlaşılır bir Python uygulamasına dönüştürmek, sonuçları bilinen optimumlarla kontrol etmek, yöntemi ikinci makalenin modeline uyarlamak ve karşılaştırılabilir gerçek deney kayıtları üretmektir. Yazılım dört Python dosyasıyla, fonksiyon tabanlı biçimde geliştirilmiştir. NumPy, Matplotlib ve standart kütüphane dışında çalışma zamanı bağımlılığı yoktur.

## 2. Literatür araştırması

Abdel-Basset ve diğerleri [1], sürekli meta-sezgiselleri transfer fonksiyonlarıyla ikili problemlere dönüştürür. HDE, ikili DE ile Repair Operator 2'nin birleştirilmesidir. Makale KP01 yanında MKP ve başka knapsack uygulamalarını da içerir. Bu projenin deneysel doğrulaması KP01 ile sınırlıdır. Kaynaktaki en başarılı yöntem her durumda HDE değildir. Çalışmanın amacı HDE'nin üstünlüğünü önceden kabul etmek değildir.

Lv ve diğerleri [2], işlem süresi başlangıç zamanıyla orantılı artan işleri hazır olma zamanları altında ele alır. Amaç toplam ağırlıklı tamamlanma süresidir. Kaynak, dal-sınır, UB, NEH, SA ve TS yaklaşımları sunar. Projede yeterince tanımlanan UB, NEH ve SA uygulanmıştır. TS'nin komşuluk ayrıntıları ve tabu süresi açık olmadığından yeni bir TS varyantı özgün yöntem gibi sunulmamıştır. Küçük boyutlarda kullanılan bütün permütasyonları tarama, kaynağın BB algoritmasının yeniden uygulaması değildir.

Rastgele anahtarlar, ekleme komşuluğu ve UB ile başlatmanın HDE ile birlikte kullanımı bu projenin uyarlamasıdır. İki makalede bu birleşik iş sıralama HDE yöntemi bulunmaz.

## 3. Yöntem ve metodoloji

Çalışma sırasıyla kaynak incelemesi, knapsack uygulaması, kesin optimumla denetim, iş sıralama uyarlaması, eşit değerlendirme bütçeli deneyler ve sonuçların bağımsız aritmetik kontrolünden oluşur. HDE_Y varyantı ayrı bir deneyde değerlendirilir.

| Dosya | Sorumluluk |
|---|---|
| [knapsack.py](../knapsack.py) | HDE, transferler, RO2 ve ortak DE mutasyon/çaprazlama |
| [dogrulama.py](../dogrulama.py) | Benchmark edinme/okuma, SHA256, kesin DP, makale referansları |
| [scheduling.py](../scheduling.py) | Amaç fonksiyonu, UB, NEH, SA, temel HDE ve ayrı HDE_Y seçeneği |
| [deneyler.py](../deneyler.py) | Sentetik deneyler ve kayıtlı örnek/tohumlarla eşleştirilmiş yöntem incelemesi |

Ayrıntılı denklem-kod eşlemesi, RO2 örneği ve 12 satırlık makale karşılaştırması [Doğrulama Raporu](Dogrulama_Raporu.md) içindedir.

## 4. Matematiksel modeller

### 4.1. 0/1 Knapsack

$$\max f(x)=\sum_{j=1}^{n}p_jx_j,$$

$$\sum_{j=1}^{n}w_jx_j\le C,\qquad x_j\in\{0,1\}.$$

Kârlar negatif olmayan, ağırlıklar pozitif sayılardır. HDE'nin sürekli genotipleri transfer fonksiyonuyla ikili fenotiplere dönüşür. RO2 önce düşük kâr/ağırlık oranlı seçili eşyaları çıkarır, sonra uygun yüksek oranlı eşyaları ekler. İkili çözümün uygunluğu son yük hesabıyla kontrol edilir.

Makalenin Denklem 1'indeki `<` ile RO2'deki `<=` tutarsızlığında kod `<=` seçer. Tablo 3'teki sabit F ile Denklem 14–15'teki uyarlamalı F; V3 payındaki tanımsız `a`; genotip, popülasyon büyüklüğü, transfer seçim sıklığı, sıfır payda ve ceza ayrıntıları raporda açık varsayımlar olarak ele alınır. Bu ayrıntılar birebir yazar kodu eşdeğerliğini doğrulamaya izin vermez.

### 4.2. Oransal bozulmalı tek makine

İş sırası $\pi$ ve başlangıç $C_0=t_0>0$ için:

$$S_{\pi_k}=\max(C_{\pi_{k-1}},r_{\pi_k}),$$

$$\widehat p_j=b_jS_j,\qquad C_j=(1+b_j)S_j,$$

$$\min TWCT=\sum_{j=1}^{n}w_jC_j.$$

`r_j` hazır olma zamanı, `b_j` bozulma oranı ve `w_j` işin ağırlığıdır. **Sabit bir temel işlem süresi terimi yoktur.** Her iş bir kez işlenir, işler kesilmez, makinede çakışma olmaz. Pozitif ağırlık ve negatif olmayan bozulma altında belirli bir sıra için erken başlatma en iyi sonucu verir. Bu nedenle gereksiz bekleme kararı ayrıca aranmaz.

Sayısal `t0` kaynakta verilmediğinden 1 seçilmiştir. Makalenin deney dağılımlarında bütün `r>=1` olduğu için bu seçim ilk işi yapay olarak geciktirmez. `b=[0.1,0.2]`, `r=[3,1]`, `w=[2,1]` için `[0,1]` sırası 10.56, `[1,0]` sırası 7.8 TWCT verir. Bu el hesabı testlerde yer alır.

Kaynağın kısıt denklemleri hazır olma zamanından ve önceki işin bitişinden erken başlamamayı gerektirir. Açıklama metnindeki aksi yönde okunabilen ifade yerine denklemler izlenmiştir. MIP veya BB uygulaması yapıldığı iddia edilmez.

## 5. HDE algoritmasının uyarlanması

İlk makalenin çekirdeği:

$$v_i=x_i+F_1(x_a-x_b)+F_2(x_c-x_d),$$

$$F_1=\frac{f_i-f_{r_1}}{f_w-f_{r_1}},\qquad F_2=\frac{f_i-f_{r_2}}{f_w-f_{r_2}}.$$

Binom çaprazlamada `Cr=0.3` ve zorunlu bir mutant bileşeni bulunur. İş sıralama uygulamasında amaç minimizasyon olduğu için en kötü puan popülasyonun en büyük TWCT değeridir. Daha küçük puan elitist seçimle kabul edilir. Sıfır paydada ilgili fark katsayısı 0 yapılması, kaynakta tanımlanmayan sayısal korumadır.

Her işin bir sürekli anahtarı vardır. Anahtarların kararlı artan sırası iş permütasyonudur. Örneğin `[0.72,0.15,0.46,0.25]`, birden başlayan iş numaralarıyla `[2,4,3,1]` verir. Eşit anahtarlarda iş indeksi korunur. Böylece yinelenen veya kaybolan iş üretilmez.

| Bileşen | Knapsack | Temel sıralama HDE | HDE_Y |
|---|---|---|---|
| Çekirdek | Sürekli DE, Denklem 13–16 | Aynı çekirdek | Aynı çekirdek |
| Fenotip | İkili vektör | Anahtarların permütasyonu | Aynı temsil |
| Amaç | Kârı maksimize et | TWCT'yi minimize et | Aynı amaç |
| Başlangıç | Rastgele | Bir UB bireyi, N−1 rastgele birey | Değişmez |
| Hibrit adım | RO2 | Ham adayda tek rastgele ekleme | Mevcut bireyde bir işin tüm yeni ekleme konumları |

Başlangıç maliyeti UB'nin dört değerlendirmesi ve N−1 rastgele sıradır. UB bireyinin anahtarları sıra konumlarının `(k+0.5)/n` değerleriyle kodlanır. Yerel komşu kabul edilince aynı kodlama kullanılır. Ham aday kabul edilirse kendi sürekli anahtarları saklanır. Bu farklı ölçeklerin birlikte kullanımı temel uyarlamanın incelenmesi gereken özelliklerinden biridir.

HDE_Y, `iyilestirme=True` ile açıkça seçilen proje varyantıdır. Rastgele bir işi, elitist seçimden sonraki mevcut bireyden çıkarır. Diğer bütün ekleme konumlarını sabit merkez etrafında dener ve daha iyi komşuyu saklar. Her değerlendirme toplam FE bütçesinden sayılır. Bütçe ortada biterse o ana kadar gerçekten değerlendirilen en iyi çözüm döner. DE denklemi, başlangıç yöntemi ve parametreler değiştirilmez. Varsayılan `iyilestirme=False`, temel yöntemi korur.

## 6. Karşılaştırma yöntemleri

**UB**, kaynak Algoritma 1'e göre artan hazır olma zamanı, artan bozulma, artan `b/[w(1+b)]` ve azalan ağırlık sıralarını değerlendirir; en iyiyi seçer. Maliyeti dört tam amaç değerlendirmesidir.

**NEH**, UB sırasının ilk iki işini iki kısmi sırada dener. Sonraki işi kısmi sıranın bütün konumlarına ekleyerek en küçük kısmi TWCT'yi seçer. Kaynakta olmayan UB koruması eklenmez. Bu nedenle son NEH sonucu UB'den kötü olabilir. Farklı uzunluktaki kısmi amaçlar, tam çözüm yakınsaması olarak çizilmez.

**SA**, UB başlangıcı ve rastgele iki işi yer değiştiren PI komşuluğunu kullanır. `delta=TWCT(aday)-TWCT(mevcut)` için kötüleşme olasılığı `exp(-k*delta)` ve `eta=1`'dir. En iyi çözüm ayrıca korunur. Kaynağın “original schedule” ifadesinin mevcut sıra olarak yorumlanması açık tercihtir. Fark normalize edilmez ve ek soğutma kuralı getirilmez. Kaynak varsayılanı `1000*n` adımdır; eşit FE deneyinde başlangıcın dört değerlendirmesi dahil bütçe kullanılır.

**Kesin kontrol**, `n<=8` deney örneklerinde bütün permütasyonları tarar. Yardımcı fonksiyon en fazla dokuz işe izin verir. Daha büyük örneklerde kesinlik iddiası yoktur. Tek işte SA, değiştirilecek iki iş bulunmadığı için UB maliyetinde tamamlanabilir; bu bir bütçe aşımı veya çözüm hatası değildir.

## 7. Deneysel protokol

### 7.1. Knapsack verileri

Üç Pisinger benchmark ailesinden 100, 200, 500 ve 1000 eşyalı 12 gerçek dosya kullanılmıştır [3]. Dosya URL ve SHA256 bilgileri [kaynaklar.json](../sonuclar/veri/knapsack/kaynaklar.json) içindedir. `n/C/DP optimumu`, ilk makalenin Tablo 4'üyle eşleşir. Bu eşleşme yazarların tam eşya dizileriyle aynı veriyi kullandığımızın bağımsız kanıtı değildir. Ham eşya dizileriyle kaynağın sonunda bulunan optimum bit dizisi ayrılmıştır. Bu bit dizisi algoritmaya verilmez.

### 7.2. İş sıralama örnekleri

Kaynak [2] şu dağılımları kullanır:

- `b`: `[0.05,0.10]`, `[0.10,0.15]`, `[0.05,0.15]` aralıklarında sürekli uniform.
- `r`: `[1,50]`, `[50,100]`, `[1,100]` aralıklarında uçlar dahil tamsayı uniform.
- `w`: `[1,10]` aralığında uçlar dahil tamsayı uniform.
- Boyutlar: 15, 20, 25, 30, 35, 40. Dokuz dağılım birleşiminin her birinde 20 örnek, toplam 1080 örnek.

Yazarların ham örnekleri ve tohumları yayımlanmamıştır. Projede aynı dağılımlardan **yeni sentetik veriler** üretilmiştir. Bunlar kaynağın özgün ham verisi olarak sunulmaz.

Ana alt deney `n=6,8,15,30,40`, üç eşleştirilmiş dağılım birleşimi, birleşim başına iki örnek ve stokastik yöntem başına beş tekrardan oluşur. Toplam 30 farklı örnek, 300 stokastik koşu ve 60 deterministik çalıştırma vardır. HDE ve SA'nın her koşusu tam 4000 FE'dir. N=30, Cr=0.3, t0=1 ve temel tohum 2026'dır. Küçük n=6,8 boyutları kesin doğrulama amacıyla eklenmiştir.

Örnek tohumları `SeedSequence([2026,n,b_no,r_no,ornek_no])`, koşu tohumları buna tekrar ve ayrı bir son bileşen eklenerek oluşturulur. Sıra, iş bazındaki bütün veriler ve gerçek tohumlar CSV'de saklanır. Veri alt kümesi seçilince aynı örneğin tohumu değişmez.

### 7.3. Adalet, istatistik ve referans

HDE ve SA'nın başlangıç değerlendirmeleri aynı bütçeye dahildir. NEH'nin kısmi değerlendirmeleri de birer FE sayılır; kısa bir kısmi değerlendirme ile tam sıra değerlendirmesinin süre maliyeti aynı değildir. UB/NEH deterministik olduğundan bir kez çalıştırılır ve örnek içi standart sapmaları boş bırakılır. Bütçeyi doldurmak için yapay tekrar yapılmaz.

Her örnek/yöntem için en iyi, ortalama, `ddof=1` örnek SD ve ortalama duvar süresi kaydedilir. Boyut özeti, örneklere eşit ağırlık verir. Örnekler arası sapma SD'si ile aynı örnekteki koşular arası SD ayrı sütunlardır.

Küçük boyutta referans kesin OPT'dir. Büyük boyutta aynı örneğin bütün yöntem/koşularında bulunan en küçük değer BKS'dir. Oran `TWCT/ref`, yüzde sapma `100(TWCT-ref)/ref`'tir. Sıfır BKS sapması optimum kanıtı değildir. HDE_Y eklenen yeni karşılaştırmada ortak BKS yeniden hesaplanır; eski ve yeni BKS tablosu doğrudan karıştırılmaz.

## 8. Deneysel sonuçlar

### 8.1. Knapsack doğrulaması

240 ana koşunun 218'i optimumdadır. Bütün 12 örnekte optimum en az bir kez bulunmuştur. Dokuz örnekte bütün koşular optimumdadır. Ortalama sapması sıfır olmayan örnekler:

| Örnek | OPT | Python ortalama | Örnek SD | Ortalama sapma (%) |
|---|---:|---:|---:|---:|
| K150 | 28857 | 28855.85 | 5.14296 | 0.003985 |
| K250 | 4566 | 4564.30 | 3.55557 | 0.037232 |
| K2100 | 9052 | 9051.15 | 0.36635 | 0.009390 |

Makale ortalamaları ve program sonuçları [Doğrulama Raporu'nun tam tablosunda](Dogrulama_Raporu.md#6-gerçek-sonuçlar-ve-makale-karşılaştırması) ayrı gösterilir. Bazı Python ortalamalarının daha yüksek olması, kaynak uygulama belirsizlikleri nedeniyle yöntem üstünlüğü kanıtı değildir.

### 8.2. Temel sıralama deneyi

Kaynak: [boyut_ozeti.csv](../sonuclar/scheduling/boyut_ozeti.csv). Her boyuttaki altı örneğin ortalama bağıl sapması (%):

| n | Referans | UB | NEH | HDE | SA |
|---:|---|---:|---:|---:|---:|
| 6 | Kesin OPT | 0.3109 | 0.0000 | 0.0000 | 0.0000 |
| 8 | Kesin OPT | 1.5838 | 0.3299 | 0.0000 | 0.3076 |
| 15 | BKS | 7.3183 | 0.0137 | 0.7973 | 2.0746 |
| 30 | BKS | 25.5273 | 0.3731 | 14.8553 | 0.7402 |
| 40 | BKS | 45.2283 | 1.1996 | 35.2058 | 0.5741 |

HDE bütün n=6 ve n=8 koşularında kesin optimuma ulaşmıştır. Büyük boyutlarda temel uyarlamanın performansı zayıflamıştır. Bu sonuçlar başarı seçimi yapmadan, bütün alt deney örneklerini kapsar.

![Temel sıralama karşılaştırması](../sonuclar/scheduling/karsilastirma.png)

![Temel sıralama yakınsaması](../sonuclar/scheduling/yakinsama.png)

### 8.3. Daha uzun bütçe ve sabit-F incelemesi

`n=15,30,40` için ana deneydeki ilk örnekler üçer tekrarla yeniden çalıştırılmıştır. Toplam dokuz örnek ve 54 stokastik koşuda SA `1000*n` adım, HDE aynı `1000*n+4` toplam FE kullanmıştır. HDE'nin BKS'ye ortalama sapmaları sırasıyla %0.0000, %2.4730, %12.8679; SA'nın %0.0720, %0.3284, %0.3672'dir. Örnek/tekrar sayısı ve BKS farklı olduğundan bu ortalamalar 4000 FE tablosuyla doğrudan eşlenmez. Kaynak [scheduling_makale_butcesi](../sonuclar/scheduling_makale_butcesi/boyut_ozeti.csv) klasörüdür.

Knapsack'te sabit F=0.5 ayrı beşer koşuyla denenmiştir. K150, K250 ve K3100 ortalama sapmaları %0.2017, %0.2015, %1.8735'tir. Bu sınırlı sonuçlar uyarlamalı F'nin bütün problemlerde üstün olduğu iddiasına dönüşmez. Eski sonuçlar korunur.

### 8.4. Eşleştirilmiş HDE_Y incelemesi

Önceden kayıtlı 30 örneğin bütün 150 HDE tohum eşleşmesi kullanıldı. HDE, HDE_Y ve SA yeniden çalıştırıldı: **450 stokastik koşu**, ayrıca UB/NEH için **60 deterministik çalışma**. Her stokastik koşu başlangıç dahil tam 4000 FE kullandı. Kaynak örnek dosyası byte düzeyinde kopyalandı. Temel HDE'nin bütün 150 çözümü önceki tohum kayıtlarıyla aynı bulundu. İşlem sırası yöntemler arasında dönüşümlüdür. Eski sonuç klasörlerine yazılmadı.

Kaynaklar: [ham koşular](../sonuclar/scheduling_iyilestirme/ham_kosular.csv), [özet](../sonuclar/scheduling_iyilestirme/karsilastirma.csv), [eşleştirilmiş farklar](../sonuclar/scheduling_iyilestirme/eslesmis_farklar.csv), [tanılama](../sonuclar/scheduling_iyilestirme/tanilama.csv).

| n | Referans | UB sapma % | NEH sapma % | HDE sapma % | HDE_Y sapma % | SA sapma % |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | OPT | 0.3109 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 8 | OPT | 1.5838 | 0.3299 | 0.0000 | 0.0000 | 0.3076 |
| 15 | BKS | 7.3183 | 0.0137 | 0.7973 | 1.0319 | 2.0746 |
| 30 | BKS | 25.5273 | 0.3731 | 14.8553 | 13.8241 | 0.7402 |
| 40 | BKS | 45.2283 | 1.1996 | 35.2058 | 32.5715 | 0.5741 |

Bu karşılaştırmada ortak BKS, yeni varyant dahil bütün yöntemlerden hesaplandı; mevcut kayıtlarda eski BKS değerlerini değiştiren bir sonuç çıkmadı. Sonuçlar yalnız kazanan koşuları seçmez.

| n | HDE_Y daha iyi | Eşit | HDE_Y daha kötü | Eşleşme başına ort. iyileşme % |
| --- | --- | --- | --- | --- |
| 6 | 0 | 30 | 0 | 0.0000 |
| 8 | 0 | 30 | 0 | 0.0000 |
| 15 | 16 | 7 | 7 | -0.2331 |
| 30 | 23 | 0 | 7 | 0.8662 |
| 40 | 24 | 0 | 6 | 1.7602 |

İyileşme yüzdesi `100*(TWCT_HDE-TWCT_HDE_Y)/TWCT_HDE` olarak her tohum çiftinde ayrı hesaplanır. Negatif değer kötüleşmedir. Toplam **63 daha iyi, 67 eşit, 20 daha kötü** sonuç vardır. n=15 ortalaması kötüleşmiştir. n=30 ve n=40 için ortalama tohum çifti iyileşmesi yaklaşık %0.8662 ve %1.7602'dir. Bu değerler BKS sapmasındaki yüzde puan değişimiyle karıştırılmamalıdır. Yeni varyantın büyük örneklerdeki kazancı sınırlı kalmış; SA ve NEH'ye genel üstünlük sağlamamıştır.

![Eşleştirilmiş inceleme](../sonuclar/scheduling_iyilestirme/karsilastirma.png)

![Yeni yöntemlerin aynı FE yakınsaması](../sonuclar/scheduling_iyilestirme/yakinsama.png)

### Ölçülen arama davranışı

Aşağıdaki değerler her boyuttaki 30 stokastik koşunun son tanılama kaydı üzerinden hesaplanır. Farklı sıra oranı popülasyondaki benzersiz permütasyon sayısının N'ye oranıdır. Aynı ham sıra oranı, mutasyon/çaprazlama sonrası sıra değişmeyen ham adayların oranıdır. Anahtar aralığı, sürekli vektörlerin en büyük ve en küçük bileşenlerinin farkının koşular arası medyanıdır.

| n | Yöntem | Farklı sıra % | Aynı ham sıra % | Anahtar aralığı medyan | Ham FE ort. | Yerel FE ort. |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | HDE | 7.78 | 77.092 | 3.7122 | 1984.0 | 1983.0 |
| 6 | HDE_Y | 6.11 | 80.131 | 0.9006 | 662.0 | 3305.0 |
| 8 | HDE | 30.78 | 46.064 | 2.9688 | 1984.0 | 1983.0 |
| 8 | HDE_Y | 28.56 | 49.772 | 0.9414 | 496.0 | 3471.0 |
| 15 | HDE | 100.00 | 7.888 | 3.3789 | 1984.0 | 1983.0 |
| 15 | HDE_Y | 100.00 | 4.151 | 1.1437 | 265.0 | 3702.0 |
| 30 | HDE | 100.00 | 0.625 | 4.0489 | 1984.0 | 1983.0 |
| 30 | HDE_Y | 100.00 | 0.426 | 1.0582 | 133.0 | 3834.0 |
| 40 | HDE | 100.00 | 0.365 | 3.1938 | 1984.0 | 1983.0 |
| 40 | HDE_Y | 100.00 | 0.133 | 0.9750 | 100.0 | 3867.0 |

Büyük boyutlarda her iki yöntemin son popülasyonunda farklı sıra oranı %100'dür. Bu kaba ölçüye göre çeşitlilik çökmesi gözlenmemiştir; bütün sıraların birbirinden uzak veya kaliteli olduğu anlamına gelmez. Ham sıranın değişmeme oranı n=30/40 için temel HDE'de %1'in altındadır. Bu nedenle büyük boyut zayıflığı yalnız “aynı sıra tekrar üretiliyor” açıklamasına bağlanamaz. Temel arama sürekli ilerleme gösterebilse de kaliteli permütasyonlara yönelme ve yerel bilgi kullanımı sınırlıdır. HDE_Y aynı bütçede çok daha az DE adımı yapar. Tek işin konum taraması kısmen yardımcı olmuş, tek başına sorunu çözmemiştir. N, Cr veya başlangıç tohumları değiştirilmedi; parametre üstünlüğü ve NEH ile tohumlama etkisi ayrıca test edilmemiştir.

## 9. Performansın tartışılması

| Etken | Mekanizma ve yorum sınırı |
|---|---|
| Rastgele anahtar temsili | Farklı sürekli vektörler aynı sırayı verebilir. Büyük bir vektör hareketi, amaçta ilerleme anlamına gelmez. |
| Mutasyon ve çaprazlama | Amaçtan türeyen katsayılar ile Cr=0.3, ikili problemden alınmıştır. Permütasyon problemi için en iyi parametre oldukları kanıtlanmamıştır. |
| Çeşitlilik | Farklı permütasyon sayısı, farklı uygunluk sayısı ve anahtar aralığı ölçülür. Yalnız kötü sonuçtan çeşitlilik çökmesi sonucu çıkarılmaz. |
| Başlangıç | UB yalnız bir bireyi başlatır; diğer 29 birey rastgeledir. NEH tohumu eklemek ayrı bir değişiklik olurdu ve bu incelemede yapılmamıştır. |
| Yerel arama | Temel yöntem, kabul edilmeyebilen ham adayın tek rastgele ekleme komşusuna bakar. HDE_Y mevcut bireyde bir işin bütün konumlarını dener. |
| Parametre seçimi | N, Cr ve F aynı tutulur. Bir parametre taramasının yalnız kazananı rapora alınmamıştır. |
| FE bütçesi | HDE_Y bir yerel taramada daha çok FE harcadığından aynı bütçede daha az DE adımı yapabilir. Eşit FE, eşit nesil veya eşit süre değildir. |
| Erken yakınsama | Düzleşen en iyi değer eğrisi tek başına popülasyonun çöktüğünü göstermez. Ölçülen son çeşitlilik ve değişmeyen ham sıra oranıyla birlikte yorumlanır. |

Tanılama ölçümü ek rastgele sayı veya amaç değerlendirmesi üretmez. Temel yöntemin tanılama açık/kapalı sonuçları ve önceki kodla sonuç geçmişi karşılaştırılmıştır. Gözlemler neden-sonuç kanıtı değildir; yeni varyant bir operatör paketini, yani merkez seçimi ile ekleme kapsamını birlikte değiştirir. Ayrı ablasyon deneyi yapılmadan kazancın tamamı yalnız konum sayısına bağlanamaz.

## 10. Sınırlılıklar

1. Yazar kodu ve eksik HDE ayrıntıları nedeniyle birebir ilk makale tekrarı doğrulanamamıştır. V3, F, genotip ve diğer tercihler kaynak bilgisiymiş gibi sunulmaz.
2. Benchmark aynasının n/C/OPT eşleşmesi yazarların eşya dizilerinin kimliğini kanıtlamaz. İkinci makalenin özgün ham verilerine ulaşılamamıştır.
3. Makaledeki 1080 örnekli tam deney çalıştırılmamıştır. Komut seçeneğinin bulunması bu deneyin tamamlandığı anlamına gelmez.
4. Büyük boyutta OPT yerine BKS kullanılır. Yeni yöntem BKS'yi değiştirebilir. Farklı BKS'lere göre yüzdeler doğrudan eşlenmez.
5. Eski knapsack ara geçmişleri koşu bazında eksiktir. Son değer ve son SD denetlenmiştir; bütün ara SD'ler bağımsız yeniden kurulamaz. Yeni koşular bu geçmişleri saklar.
6. Eski süreler başka deney süreçleriyle örtüşmüştür. Yeni yöntem karşılaştırması program içinde sırayladır; işletim sistemi yükü yine kontrol edilmez. Süreler kontrollü hız üstünlüğü kanıtı değildir.
7. Aynı görülen örneklerde geliştirilen HDE_Y için bağımsız test kümesi yoktur. P-değeri, güven aralığı veya bütün problem ailesine üstünlük iddiası üretilmemiştir. Eşleştirilmiş iyi/eşit/kötü sayıları açıklayıcıdır.
8. Kaynak [2]'nin bazı tablolarında ortalama maksimumdan büyüktür. Örneğin Tablo 2'de BB için 122106/106339 ms ve Tablo 5'te TS için 1.17090/1.15716 oranları görülür. Sonuçtaki maksimum BB süresi de bir tablo maksimumundan küçüktür. Bunlar programla doğrulanmış değerler değildir.

## 11. Doğruluk ve tekrarlanabilirlik

Önceki doğrulama sürecinde kaynak PDF'lerin bütün 25 ve 15 sayfası incelenmiş, kritik denklemler ve algoritmalar görsel olarak kontrol edilmiştir. Kapasite, kâr, permütasyon, hazır olma, çakışmama, gerçek FE ve son değerler denetlenmiştir. On iki küçük sıralama örneği bağımsız tam taramayla yeniden kontrol edilmiştir. Dört Python dosyası terminalde çalıştırılmıştır.

Önceki denetimde RO2 sayısal kapasite ihlali, sonsuz amaç değeri, DP boyut/taşma hatası, karışabilir Kiril parametresi, yinelenen boyutların bağımsız sayılması ve eski/yarım çıktıların karışması giderilmiştir. Denetim özeti [kontrol_ozeti.json](../sonuclar/kontroller/kontrol_ozeti.json) içindedir. Bu sonuçlar ayrı bir büyük ölçekli benchmark serisi olarak sunulmaz.

Yeni deneyler parametreleri, tohumları, kaynak örnek/kod SHA256 bilgilerini ve tamamlanma durumunu saklar. Bütün deneyler dolu çıktı klasörünü reddeder; yeni çalıştırmalarda `--cikti` ile yeni veya boş bir klasör seçilir. Kaynak makaleler çıktı klasörü olarak seçilemez. Aynı sürüm ve tohumlarla sayısal sonuçlar yeniden üretilir; duvar süresi aynı olmak zorunda değildir.

## 12. Sonuç

HDE'nin açıklanan yeniden gerçekleştirmesi seçilen knapsack benchmarklarında optimuma yakın sonuç vermiştir. Aynı çekirdeğin permütasyon problemine aktarılması geçerli çözümler üretmiş, ancak temel uyarlama büyük boyutlarda SA ve NEH'nin gerisinde kalmıştır. Çözüm temsili, yerel operatör ve bütçe tahsisi birlikte önem taşımaktadır. Çalışmanın katkısı, tek bir yönteme koşulsuz üstünlük atfetmek yerine sayısal sonuçları, kaynak belirsizliklerini ve uyarlama kararlarını tekrarlanabilir biçimde ayırmasıdır.

HDE_Y yalnız sınırlı bir iyileşme sağlamıştır. Büyük örneklerde farklı permütasyon oranı %100 olduğundan ölçülen kaba çeşitlilik çökmesi gözlenmemiştir. Sonraki bir araştırmada permütasyon uzaklığı, farklı başlangıç stratejileri ve bağımsız test örnekleri ayrıca incelenebilir. Bunlar bu teslimde yapılmış deneyler değildir.

## Kaynakça

1. Abdel-Basset, M., Mohamed, R., Saber, S., Hezam, I. M., Sallam, K. M. ve Hameed, I. A. (2024). *Binary metaheuristic algorithms for 0–1 knapsack problems: Performance analysis, hybrid variants, and real-world application*. Journal of King Saud University – Computer and Information Sciences, 36, 102093. [DOI: 10.1016/j.jksuci.2024.102093](https://doi.org/10.1016/j.jksuci.2024.102093).
2. Lv, Z.-G., Zhang, L.-H., Wang, X.-Y. ve Wang, J.-B. (2024). *Single Machine Scheduling Proportionally Deteriorating Jobs with Ready Times Subject to the Total Weighted Completion Time Minimization*. Mathematics, 12(4), 610. [DOI: 10.3390/math12040610](https://doi.org/10.3390/math12040610).
3. QuDataAI. *CONGA benchmark aynası*. [Depo](https://github.com/QuDataAI/CONGA). URL/SHA256 kaydı: [kaynaklar.json](../sonuclar/veri/knapsack/kaynaklar.json). Özgün koleksiyon: [Universidad del Cauca](http://artemisa.unicauca.edu.co/~johnyortega/instances_01_KP/).
