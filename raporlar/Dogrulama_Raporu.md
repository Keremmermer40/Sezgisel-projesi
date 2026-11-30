# HDE Algoritmasının 0/1 Knapsack Problemi İçin Python Uygulaması ve Doğrulama Raporu

| Öğrenci bilgisi | Değer |
|---|---|
| Ad Soyad | Hacı Kerem Mermer |
| Öğrenci Numarası | 23118080769 |
| Üniversite | Gazi Üniversitesi |
| Bölüm | Bilgisayar Mühendisliği |
| Sınıf | 3. Sınıf |
| Ders | Sezgisel Optimizasyon Algoritmaları |

## 1. Amaç ve doğrulama kapsamı

Bu rapor, Abdel-Basset ve diğerlerinin (2024) çalışmasındaki HDE yönteminin Python ile yeniden gerçekleştirilmesini ve kayıtlı deney sonuçlarının denetimini açıklar [1]. Amaç, açıklanmış bir uygulamanın matematiksel tutarlılığını, çözüm uygunluğunu ve bilinen optimumlara yakınlığını değerlendirmektir. Makalenin yazar koduna ulaşılamadığı ve bazı uygulama ayrıntıları belirsiz olduğu için birebir yazar uygulamasının yeniden üretildiği iddia edilmez.

Uygulama [knapsack.py](../knapsack.py), deney ve kesin değer kontrolü [dogrulama.py](../dogrulama.py) dosyalarındadır.

Bu rapordaki “Python sonucu”, kayıtlı gerçek bir koşudan hesaplanan değerdir. “Makale referansı”, kaynak çalışmanın Tablo 10'undan aktarılan HDE ortalamasıdır. İki tür değer tablolarda ayrı sütunlarda verilir. MKP, çok seçimli knapsack, kaynak tahsisi ve kriptosistem deneyleri ilk makalede bulunmakla birlikte bu projenin deney kapsamı KP01 ile sınırlıdır.

## 2. Matematiksel model

Her eşya için kâr `p_j`, ağırlık `w_j` ve ikili seçim değişkeni `x_j` tanımlansın. Kapasite `C` olmak üzere:

$$
\max f(x)=\sum_{j=1}^{n}p_jx_j,
\qquad \sum_{j=1}^{n}w_jx_j\le C,
\qquad x_j\in\{0,1\}.
$$

Kod sonlu ve negatif olmayan kârları, pozitif ağırlıkları ve negatif olmayan kapasiteyi kabul eder. Kaynak makalenin Denklem 1'inde kapasite için katı `<` işareti basılmıştır. Algoritma 7, örnekler ve standart benchmark tanımı `<=` kullanır. Uygulama bu ikinci seçimi izler. Bu kaynak tutarsızlığı, bütün denklemlerin harfi harfine aynı biçimde uygulandığı iddiasını engeller.

Uygun çözümün amacı seçili eşyaların toplam kârıdır. Ham uygunsuz adayın puanı 0 kabul edilir. Bu ceza seçimi kaynakta açık biçimde verilmediğinden proje kararıdır. Negatif kârlara izin verilmez. Boş çanta, en iyi değer için uygun ve güvenli başlangıç alt sınırını sağlar.

## 3. HDE bileşenlerinin gerçekleştirilmesi

### 3.1. Başlangıç ve çözüm temsili

Denklem 36 ile `N×n` boyutunda sürekli bir popülasyon oluşturulur. Her bileşen `[0,1)` aralığından eşit olasılıkla seçilir. Denklem 37'nin eşik kuralıyla `x_j>0.5` ise ikili fenotip 1, aksi durumda 0 olur. Başlangıçta RO2 çağrılmaz.

Uygulama sürekli genotipi ve değerlendirmede kullanılan ikili fenotipi ayırır. Bu yorumun dayanağı Denklem 36–38'deki ayrı gösterimler ve Algoritma 8'in 16/21. satırlarında kabul edilen sürekli `v_i` vektörünün saklanmasıdır. Başlangıcın ikili değerlerle yapıldığını söyleyen açıklama metni bu konuda tam tutarlı değildir. Dolayısıyla bu temsil seçimi açık bir yeniden gerçekleştirme yorumudur.

### 3.2. Mutasyon

İlk makalenin Denklem 13'ü uygulanır:

$$
v_i=x_i+F_1(x_a-x_b)+F_2(x_c-x_d).
$$

Makale bu şemayı “DE/rand/2” olarak adlandırır; basılı denklemde taban vektör rastgele bir birey yerine hedef `x_i`'dir. Kod denklemdeki tabanı kullanır. Ana deneylerde katsayılar Denklem 14–15'ten hesaplanır:

$$
F_1=\frac{f_i-f_{r_1}}{f_w-f_{r_1}},
\qquad
F_2=\frac{f_i-f_{r_2}}{f_w-f_{r_2}}.
$$

Burada `f_w`, mevcut popülasyonun en kötü puanıdır; maksimizasyonda en küçük puandır. Dört fark vericisi birbirinden ve hedeften farklı seçilir. Puan referansları da hedef dışındaki iki farklı bireydir. Bu ayrıntı kaynakta tam belirtilmediği için uygulama tercihi olarak kaydedilir ve `N>=5` koşulu aranır.

Payda sıfırsa ilgili farkın katsayısı 0 yapılır. Bu sayısal koruma makalede tanımlanmış bir adım olarak sunulmaz. Mutasyon sonrası sınır kırpması eklenmemiştir. Hesap sonlu sayı aralığını aşarsa program koşuyu başarısız kabul eder.

### 3.3. Çaprazlama

Denklem 16'daki binom çaprazlama kullanılır:

$$
u_{ij}=\begin{cases}
v_{ij},&U_{ij}\le Cr\text{ veya }j=j_{\mathrm{zorunlu}},\\
x_{ij},&\text{diğer durumda}.
\end{cases}
$$

Her adayda en az bir boyut mutant vektörden gelir. Ana deneylerde `Cr=0.3`'tür. Bu değer kaynakta HDE'nin parametre incelemesi ve Tablo 3 ile uyumludur.

### 3.4. Transfer fonksiyonları

Çaprazlama sonrası sürekli aday, seçilen transfer fonksiyonuyla olasılığa dönüştürülür. Denklem 38'e göre `TF(u_j)>=U_j` ise bit 1, aksi durumda 0 olur. V ailesi için başka çalışmalarda kullanılan bit çevirme kuralı eklenmez.

| Ad | Kodda kullanılan fonksiyon |
|---|---|
| S1 | `1/(1+exp(-x))` |
| S2 | `1/(1+exp(-2x))` |
| S3 | `1/(1+exp(-x/2))` |
| S4 | `1/(1+exp(-x/3))` |
| V1 | `abs(2/pi*atan(pi*x/2))` |
| V2 | `abs(tanh(x))` |
| V3 | `abs(x/sqrt(1+x²))` |
| V4 | `abs(erf(sqrt(pi)*x/2))` |

Tablo 1'de V3'ün payında tanımlanmamış `a` yazılıdır. Kodun bu payı `x` olarak yorumlaması bir düzeltme varsayımıdır. Tablo 3'te transfer seçimi `random` olarak verilir, ancak seçimin sıklığı açıklanmaz. Kod aday başına sekiz fonksiyondan birini eşit olasılıkla seçer. Sigmoid hesaplaması, büyük sayılarda gereksiz üstel taşmayı önleyen eşdeğer bir biçimde yapılır.

### 3.5. Repair Operator 2

RO2, Algoritma 7'deki DROP ve ADD aşamalarını uygular. Her eşyanın oranı `q_ij=p_j/w_ij` olarak hesaplanır ve her kısıtta azalan oran sırası oluşturulur.

1. **DROP:** İhlal edilen her kısıt için en düşük oranlı seçili eşyalardan başlanır. Eşya çıkarılınca bütün yükler güncellenir. İlgili kapasite sağlandığında sonraki kısıta geçilir.
2. **ADD:** DROP sonunda `C_i-R_i` boşluğu en küçük olan kısıt bir kez seçilir. Bu kısıtın azalan oran sırasıyla seçilmemiş eşyalar denenir. Bütün kapasiteleri sağlayan eşya eklenir.

Algoritma 7'de üretilip kullanılmayan rastgele sayılardan yeni bir olasılık kuralı türetilmez. Eşit oranlarda iş indeksi korunur. KP01 için hızlı NumPy yolu aynı DROP/ADD sonucunu verir. Çok farklı sayı ölçeklerinde basamak kaybını önlemek için yükler yeniden ölçülür ve son uygunluk kontrolü yapılır. Kapasiteye gizli bir tolerans eklenmez.

**Sayısal örnek.** Kaynaktaki iki kısıtlı örneğin kâr ve ağırlıkları aşağıdadır. Bu küçük MKP örneği yalnız RO2 adımlarını kontrol etmek için kullanılır; bir MKP deney serisi değildir.

| Eşya | Kâr | Ağırlık 1 | Ağırlık 2 | Başlangıç seçimi | Son seçim |
|---:|---:|---:|---:|---:|---:|
| 1 | 30 | 30 | 30 | 0 | 0 |
| 2 | 25 | 20 | 15 | 1 | 1 |
| 3 | 20 | 50 | 40 | 0 | 0 |
| 4 | 18 | 15 | 27 | 1 | 0 |
| 5 | 17 | 10 | 20 | 1 | 1 |
| 6 | 7 | 7 | 10 | 0 | 0 |
| 7 | 5 | 15 | 7 | 0 | 0 |
| 8 | 20 | 14 | 10 | 1 | 1 |
| 9 | 10 | 11 | 2 | 1 | 1 |
| 10 | 2 | 1 | 1 | 0 | 1 |

Kapasiteler `(60,50)`'dir. Başlangıç `{2,4,5,8,9}` yükleri `(70,74)` olur. İlk DROP, 9. eşyayı çıkarır ve yükler `(59,72)` olur. İkinci DROP, 4. eşyayı çıkarır ve `(44,45)` elde edilir. İkinci kısıtın boşluğu daha küçük olduğu için ADD onun sırasını kullanır. Önce 10, sonra 9 eklenir. Son seçim `{2,5,8,9,10}`, yükler `(56,48)`, toplam kâr 74'tür. Kaynak Tablo 2'nin bit satırı bu son ADD durumunu tam yansıtmadığından kod kontrolü basılı bit satırını kopyalamak yerine Algoritma 7'nin aritmetiğine dayanır.

### 3.6. Seçim ve değerlendirme sayacı

Ham ikili aday ve RO2 sonrası aday ayrı ayrı değerlendirilir. Daha yüksek kâr veren aday kabul edilir. Denklem 17 ile Algoritma 8'de bulunan genel minimizasyon işareti, knapsack maksimizasyonunda `>` yönünde kullanılır. Kabul edilen bireyin sürekli genotipi ile ilişkili ikili adayın puanı saklanır. Popülasyon, Algoritma 8 gibi sırayla güncellenir.

Kod gerçek amaç fonksiyonu değerlendirmelerini (FE) sayar: başlangıçta `N`, sonra ham aday için 1, onarılmış aday için 1. Kaynak Algoritma 2/8 ve Şekil 2'nin sayaç anlatımları birbirleriyle tam aynı değildir. Optimum bulunsa da erken durma yoktur. Tek sayılı bütçede son ham adaydan sonra onarım bütçesi kalmayabilir.

```text
Başlangıç sürekli popülasyonunu üret
Eşikle ikiliye çevir, N adayı değerlendir, uygun en iyiyi sakla
FE bütçesi dolmadıkça:
    Mutasyon ve binom çaprazlama ile sürekli aday üret
    Rastgele seçilen transferle ikili adayı oluştur
    Ham adayı değerlendir, daha iyiyse kabul et
    Bütçe kaldıysa RO2 uygula, yeniden değerlendir ve daha iyiyse kabul et
Uygun en iyi ikili çözümü, değerini ve gerçek FE geçmişini döndür
```

## 4. Deney verileri ve protokol

Veriler, Pisinger `knapPI` benchmarklarının QuDataAI/CONGA aynasından alınan değiştirilmemiş kopyalarıdır [3]. URL, dosya adı ve SHA256 kayıtları [kaynaklar.json](../sonuclar/veri/knapsack/kaynaklar.json) içindedir. İndirilen dosyaların `n`, kapasite ve bağımsız DP optimumları kaynak Tablo 4 ile eşleşir. Bu eşleşme, yazarların kullandığı tam eşya dizilerine bağımsız olarak ulaşıldığını kanıtlamaz. Yazarların ham koşu sonuçları yoktur.

Dosyanın ilk satırı `n C`, sonraki `n` satırı `kâr ağırlık` biçimindedir. Sonraki bilinen optimum bit dizisi HDE'ye verilmez. DP arama dışında referans optimumu hesaplar; HDE'ye optimum değeri ya da optimum çözüm aktarılmaz. Verilerin paylaşım ve indirme durumu proje [README](../README.md) dosyasında açıklanır.

| Parametre | Makale | Ana Python deneyi |
|---|---|---|
| Bağımsız koşu | 20 | Her örnek için 20 |
| Değerlendirme | Yaklaşık 50.000 | Tam 50.000 gerçek FE |
| Çaprazlama | `Cr=0.3` | `Cr=0.3` |
| Ölçek | Denklem 14–15 / Tablo 3'te 0.5 | Ana deneyde uyarlamalı denklemler |
| Transfer | `random` | Aday başına sekiz fonksiyondan eşit olasılıklı seçim |
| Popülasyon | Sayısal değer bulunamadı | `N=30`, açık proje tercihi |
| Rastgelelik | Tohumlar yayımlanmamış | Temel tohum 2026; koşu tohumları CSV'de |
| Ortam | MATLAB R2019a | Python 3.14.7, NumPy 2.5.5, Matplotlib 3.11.2 |

Tohum üretimi ana doğrulamada `temel_tohum + kaynak_satırı×10000 + tekrar_indeksi` biçimindedir. Standart 20 koşu için bütün tohumlar kayıtlıdır. Paket sürümleri ve temel parametreler [ayarlar.json](../sonuclar/knapsack/ayarlar.json) içinde yer alır. Kaynak makale Intel i3-2330M 2.20 GHz, 32 GB RAM ve 64 bit sistem bildirir. Python koşuları farklı donanımda yapılmıştır. Eski koşuların bazıları eşzamanlı deney süreçleriyle örtüşmüştür; süreler kontrollü hız karşılaştırması değildir.

## 5. İstatistiksel ölçümler

`R` koşudaki değerler `f_1,…,f_R` ise:

$$
\bar f=\frac{1}{R}\sum_{k=1}^{R}f_k,
\qquad
s=\sqrt{\frac{\sum_{k=1}^{R}(f_k-\bar f)^2}{R-1}}.
$$

En iyi değer maksimizasyonda `max(f_k)`'dır. `OPT` kesin DP optimumu olmak üzere ortalama sapma `100(OPT-\bar f)/OPT` olarak hesaplanır. Standart sapma `ddof=1` ile örnek standart sapmasıdır. Tek koşulu bir kontrolde SD boş bırakılır. Kaynakta bulunmayan SD ya da en iyi koşu değeri uydurulmaz.

## 6. Gerçek sonuçlar ve makale karşılaştırması

Ana sonuç kaynağı [karsilastirma.csv](../sonuclar/knapsack/karsilastirma.csv), koşu bazlı kanıt [ham_kosular.csv](../sonuclar/knapsack/ham_kosular.csv) dosyasıdır. “Makale ort.” yalnız [1]'in Tablo 10 HDE sütunudur.

| Örnek | n | Kesin OPT | Python en iyi | Python ort. | Python SD | Makale ort. | Python sapma (%) | OPT bulunan koşu |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| K110 | 100 | 9147 | 9147 | 9147.00 | 0.00000 | 9147.00 | 0.00000 | 20/20 |
| K120 | 200 | 11238 | 11238 | 11238.00 | 0.00000 | 11238.00 | 0.00000 | 20/20 |
| K150 | 500 | 28857 | 28857 | 28855.85 | 5.14296 | 28852.40 | 0.00399 | 19/20 |
| K1100 | 1000 | 54503 | 54503 | 54503.00 | 0.00000 | 54498.60 | 0.00000 | 20/20 |
| K210 | 100 | 1514 | 1514 | 1514.00 | 0.00000 | 1512.80 | 0.00000 | 20/20 |
| K220 | 200 | 1634 | 1634 | 1634.00 | 0.00000 | 1634.00 | 0.00000 | 20/20 |
| K250 | 500 | 4566 | 4566 | 4564.30 | 3.55557 | 4555.80 | 0.03723 | 16/20 |
| K2100 | 1000 | 9052 | 9052 | 9051.15 | 0.36635 | 9050.80 | 0.00939 | 3/20 |
| K310 | 100 | 2397 | 2397 | 2397.00 | 0.00000 | 2397.00 | 0.00000 | 20/20 |
| K320 | 200 | 2697 | 2697 | 2697.00 | 0.00000 | 2697.00 | 0.00000 | 20/20 |
| K350 | 500 | 7117 | 7117 | 7117.00 | 0.00000 | 7117.00 | 0.00000 | 20/20 |
| K3100 | 1000 | 14390 | 14390 | 14390.00 | 0.00000 | 14390.00 | 0.00000 | 20/20 |

Toplam 240 koşunun 218'inde optimum bulundu. Her örnekte optimum en az bir koşuda bulundu. Dokuz örnekte bütün koşular optimumdadır. K2100'da en iyi değer optimum olsa da 20 koşunun yalnız üçü optimumdur; bu ayrıntı yalnız en iyi değeri raporlamanın kararlılığı göstermediğini ortaya koyar. Kaynak Tablo 4'teki 2000 eşyalı örnekler, Tablo 10'da karşılaştırılabilir HDE sonucu bulunmadığından bu 12 satırlık karşılaştırmaya eklenmemiştir.

| Örnek | Python ortalama süre (s) | Makale Tablo 10 süre (s) |
|---|---:|---:|
| K110 | 3.72447 | 0.00 |
| K120 | 4.25968 | 0.02 |
| K150 | 4.95142 | 0.52 |
| K1100 | 9.35789 | 2.03 |
| K210 | 4.04981 | 2.34 |
| K220 | 3.99911 | 0.03 |
| K250 | 5.01995 | 55.87 |
| K2100 | 10.24256 | 107.51 |
| K310 | 3.99260 | 0.32 |
| K320 | 3.92592 | 0.03 |
| K350 | 4.88673 | 1.10 |
| K3100 | 10.03193 | 4.34 |

Bu süre sütunları yalnız ölçüm ve referansın ayrılması için verilir. Makaledeki `0.00` saniye yuvarlanmış değerdir; bununla hız oranı hesaplanmaz. Donanım, dil, sayaç yorumları ve işlemci yükü farklı olduğundan hız üstünlüğü sonucu çıkarılmaz.

![Makale ve Python sonuçlarının optimumdan sapması](../sonuclar/knapsack/makale_karsilastirma.png)

![Kayıtlı Python yakınsaması](../sonuclar/knapsack/yakinsama.png)

Bazı Python ortalamaları makale ortalamasından yüksektir. Açıklanan yeniden gerçekleştirme seçimleri ve yazarların ham koşularının yokluğu nedeniyle bu fark özgün HDE'ye karşı yeni bir üstünlük kanıtı değildir.

## 7. Sabit F duyarlılık deneyi

Tablo 3'ün `F=0.5` seçeneği, ana deneyden ayrı olarak K150, K250 ve K3100'da beşer koşu ve 50.000 FE ile denenmiştir. Kaynak [knapsack_F05/karsilastirma.csv](../sonuclar/knapsack_F05/karsilastirma.csv) dosyasıdır.

| Örnek | F=0.5 en iyi | F=0.5 ortalama | Örnek SD | Ortalama sapma (%) |
|---|---:|---:|---:|---:|
| K150 | 28857 | 28798.80 | 49.56006 | 0.20168 |
| K250 | 4559 | 4556.80 | 1.30384 | 0.20149 |
| K3100 | 14182 | 14120.40 | 48.15911 | 1.87352 |

Bu kayıtlı alt deneyde sabit ölçek seçeneği ana uyarlamalı seçenekten daha yüksek ortalama sapma vermiştir. Beş koşulu sınırlı inceleme, bütün problem ailesi için parametre üstünlüğü iddiası değildir. Başarısız koşular tablodan çıkarılmamıştır.

## 8. Önceki doğrulama denetimleri

Aşağıdaki testler ve düzeltmeler önceki doğrulama sürecine aittir; denetim özeti [kontrol_ozeti.json](../sonuclar/kontroller/kontrol_ozeti.json) dosyasındadır. Bu süreçte kaynak makalelerin bütün 25 ve 15 sayfası incelenmiş, kritik denklem/algoritma/tablolar görsel olarak kontrol edilmiştir. Dört Python dosyası terminalde çalıştırılmıştır.

- RO2'nin büyük/küçük ağırlıklarda basamak kaybı nedeniyle uygunsuz çözüm döndürmesi düzeltildi. `p=[1,1,1]`, `w=[1e16,1,1]`, `C=1.5` için eski yük 2 hatası giderildi.
- Sonlu girdilerden hesaplanan sonsuz kârın başarı olarak dönmesi engellendi.
- DP'de farklı uzunluktaki dizilerin sessizce kısalması, geçersiz boyut ve int64 taşması denetlendi.
- `uretec` parametresindeki karışabilir Kiril karakteri düzeltildi.
- Yinelenen sıralama boyutlarının bağımsız örnek sayılması engellendi.
- Yeni ve yarım deneylerin eski grafik/kesin çözüm dosyalarıyla karışması önlendi. Durum bilgisi çalışma başında tamamlanmamış, bütün çıktılar yazılınca tamamlanmış olur.

Bağımsız RO2 kontrolü 1000 tek kısıtlı ve 1000 çok kısıtlı tamsayı örnekte aynı DROP/ADD sonucunu, 20.000 ondalıklı örnekte uygunluğu doğrulamıştır. 240 ana ve 15 sabit-F çözümünün tamamının kâr, yük, kapasite ve özet istatistikleri tekrar hesaplanmıştır. 12 benchmark optimumu kesin DP ile tekrar kontrol edilmiştir. Düzeltilmiş kodla her örneğin ilk tohumu 50.000 FE'de tekrar çalıştırılmış ve 12/12 eski bit vektörü/değer eşleşmesi sağlanmıştır. Bu işlem 240 koşunun tamamının yeniden çalıştırılması olarak sunulmaz.

## 9. Tekrarlanabilirlik ve sonuç kayıtları

Yeni koşularda `ayarlar.json` parametreleri, seçilen problem kimliklerini, kod/veri SHA256 özetlerini ve tamamlanma durumunu saklar. Ham sonuçlar, tohumlar ve çözüm bitleri korunur. Yeni `yakinsama_kosular.csv`, en fazla 501 gerçek FE noktasında her koşunun değerini saklar. Bu dosyadan ara ortalama ve örnek SD yeniden hesaplanabilir. Eski 240 koşunun bu koşu bazlı ara geçmişi yoktur; eksik geçmişler üretilmiş gibi gösterilmemiştir. Eski kayıtların son değer ve son SD'si doğrulanmış, ortalama yakınsama eğrilerinin monotonluğu kontrol edilmiştir. Ara FE ortalama/SD'lerinin bütün eski koşulardan bağımsız yeniden kurulması mümkün değildir.

```powershell
.venv\Scripts\python.exe dogrulama.py --veri-indir
.venv\Scripts\python.exe dogrulama.py --kontrol
.venv\Scripts\python.exe dogrulama.py --cikti sonuclar/knapsack_yeni_kosu
.venv\Scripts\python.exe dogrulama.py --tekrar 5 --problemler K150 K250 K3100 --olcekleme tablo --cikti sonuclar/knapsack_F05_yeni_kosu
```

Deney komutları dolu çıktı klasörünü reddeder; yeni çalıştırmalarda `--cikti` ile yeni veya boş bir klasör seçilir. Aynı paket sürümleri ve tohumlar aynı çözüm geçmişini üretmek içindir; duvar süresinin birebir aynı olması beklenmez. Deneylerdeki çalışma zamanı kısıt kontrolleri `python -O` ile kapanmaz. Assert kullanan kısa kontrol paketleri `-O` altında başarı yazdırmak yerine çalışmayı reddeder.

## 10. Sonuç ve kanıt sınırı

Açıklanan HDE yeniden gerçekleştirmesi uygun çözümler üretmiş ve seçilen gerçek benchmarklarda bilinen optimumlara yakın sonuç vermiştir. Model, gerçek değerlendirme sayacı, RO2 aritmetiği, tekrarlanabilirlik ve kayıtlı sonuçların son istatistikleri denetlenmiştir. Yazar kodu, ham 20 koşu, kesin popülasyon büyüklüğü ve kaynak belirsizlikleri çözülemediği için “makalenin bütün deneyleri birebir yeniden üretildi” sonucu çıkarılamaz. P-değeri veya istatistiksel üstünlük iddiası hesaplanmamıştır. Bu rapor, doğrulanan noktaları ve doğrulanamayan kaynak ayrıntılarını birlikte kaydeder.

## Kaynakça

1. Abdel-Basset, M., Mohamed, R., Saber, S., Hezam, I. M., Sallam, K. M. ve Hameed, I. A. (2024). *Binary metaheuristic algorithms for 0–1 knapsack problems: Performance analysis, hybrid variants, and real-world application*. Journal of King Saud University – Computer and Information Sciences, 36, 102093. [DOI: 10.1016/j.jksuci.2024.102093](https://doi.org/10.1016/j.jksuci.2024.102093).
2. Lv, Z.-G., Zhang, L.-H., Wang, X.-Y. ve Wang, J.-B. (2024). *Single Machine Scheduling Proportionally Deteriorating Jobs with Ready Times Subject to the Total Weighted Completion Time Minimization*. Mathematics, 12(4), 610. [DOI: 10.3390/math12040610](https://doi.org/10.3390/math12040610).
3. QuDataAI. *CONGA: instances_01_KP/large_scale benchmark aynası*. [Veri dizini](https://github.com/QuDataAI/CONGA/tree/main/data/instances_01_KP/large_scale). Dosya URL ve özetleri: [kaynaklar.json](../sonuclar/veri/knapsack/kaynaklar.json).
