# HDE ile Knapsack ve Tek Makine İş Sıralama

**Hazırlayan:** Hacı Kerem Mermer  
**Üniversite:** Gazi Üniversitesi  
**Bölüm:** Bilgisayar Mühendisliği — 3. Sınıf  
**Ders:** Sezgisel Optimizasyon Algoritmaları

Sezgisel Optimizasyon Algoritmaları dersi için fonksiyon tabanlı Python projesi. HDE, 0/1 knapsack üzerinde yeniden gerçekleştirilir, bilinen optimumlarla denetlenir ve oransal bozulmalı tek makine iş sıralamaya uyarlanır. Dört Python dosyası, NumPy, Matplotlib ve standart kütüphane kullanılır.

## Kaynak makaleler ve yöntemler

1. Abdel-Basset ve diğerleri (2024), *Binary metaheuristic algorithms for 0–1 knapsack problems*. [DOI: 10.1016/j.jksuci.2024.102093](https://doi.org/10.1016/j.jksuci.2024.102093). HDE, transferler ve RO2 kaynağı.
2. Lv ve diğerleri (2024), *Single Machine Scheduling Proportionally Deteriorating Jobs with Ready Times Subject to the Total Weighted Completion Time Minimization*. [DOI: 10.3390/math12040610](https://doi.org/10.3390/math12040610). Sıralama modeli ve UB/NEH/SA kaynağı.

Knapsack kârı maksimize eder. Sıralamada `S=max(C_önceki,r)`, `p=b*S`, `C=(1+b)*S` ile `sum(w*C)` minimize edilir. Sabit işlem süresi terimi yoktur. Temel sıralama HDE'si sürekli anahtarları sıralar ve tek rastgele ekleme komşusu dener. Ayrı **HDE_Y** seçeneği, mevcut bireyde bir işin bütün yeni ekleme konumlarını aynı FE bütçesinde dener. Sıralama yöntemleri bu projenin uyarlamalarıdır.

## Dosya yapısı

```text
knapsack.py        HDE, transferler, RO2 ve ortak DE adımı
dogrulama.py      Benchmark edinme, kesin DP, makale karşılaştırması
scheduling.py    Amaç, UB, NEH, SA, temel HDE ve ayrı HDE_Y
deneyler.py      Deneyler ve eşleştirilmiş performans incelemesi
requirements.txt Sabitlenmiş iki çalışma zamanı bağımlılığı
raporlar/        Doğrulama Raporu ve Proje Raporu
Proje Sunumu/    PDF sunum
sonuclar/        Ham koşular, istatistikler, ayarlar, kaynak kayıtları
Makaleler/       Yerel PDF'ler; Git'e dahil edilmez
```

## Kurulum

Python **3.12 veya üzeri** gerekir. Test ortamı Python **3.14.7**, NumPy **2.5.5**, Matplotlib **3.11.2**. Paketler requirements.txt içinde sabittir. Aşağıdaki komutları proje ana klasöründe çalıştırın.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe dogrulama.py --veri-indir
```

Windows'ta `python` bulunmuyorsa kurulu yorumlayıcının tam yolunu veya `py -3` kullanın. Aktivasyon gerekmez. Linux/macOS için `.venv/bin/python` kullanılır. İndirme komutu kaynaklar.json içindeki URL ve SHA256 kayıtlarını kullanır. Erişim yoksa aynı bağlantılardan dosyaları edinip belirtilen adlarla yerleştirin.

## Çalıştırma

```powershell
.venv\Scripts\python.exe knapsack.py
.venv\Scripts\python.exe dogrulama.py --kontrol
.venv\Scripts\python.exe scheduling.py --kontrol
.venv\Scripts\python.exe scheduling.py
# Yeni klasörler eski sonuçları korur.
.venv\Scripts\python.exe dogrulama.py --cikti sonuclar/knapsack_yeni
.venv\Scripts\python.exe deneyler.py --cikti sonuclar/scheduling_yeni
# Aynı kayıtlı örnek, tohum ve FE ile HDE/HDE_Y/SA karşılaştırması.
.venv\Scripts\python.exe deneyler.py --performans-incele --cikti sonuclar/performans_yeni
```

Knapsack varsayılanı 12 örnek × 20 koşu × 50.000 FE. Sıralama varsayılanı 30 sentetik örnek, stokastik yöntem başına beş tekrar ve 4000 FE. UB/NEH birer deterministik geçiştir. Bütün deney komutları dolu çıktı klasörünü reddeder; her yeni deneyde `--cikti` ile yeni veya boş bir klasör seçin. Performans incelemesi kaynak klasörünü `--kaynak` ile seçer; proje içindeki sonuç klasörlerini kullanın. Uzun kaynak bütçesi `deneyler.py --butce 0 --cikti sonuclar/scheduling_uzun_yeni`; kaynak boyut/dağılım sayıları `--makale` ile seçilir. 1080 örnekli tam deney çalıştırılmadı.

## Gerçek sonuçların özeti

**Knapsack:** 218/240 koşu optimumda. Her örnekte optimum en az bir kez bulundu. Ortalama sapması kalan K150, K250, K2100 için sapmalar `%0.00399`, `%0.03723`, `%0.00939`. [Tam tablo](sonuclar/knapsack/karsilastirma.csv), makale referansları ve Python sonuçlarını ayrı gösterir.

![Knapsack karşılaştırması](sonuclar/knapsack/makale_karsilastirma.png)

**Sıralama:** Yeni karşılaştırma 30 örnek, 450 stokastik koşu ve 60 deterministik çalıştırma içerir. HDE/HDE_Y/SA aynı veri, tohum ve tam 4000 FE kullanır. Altı örneğin ortalama bağıl sapması (%):

| n | Referans | NEH | HDE | HDE_Y | SA |
|---:|---|---:|---:|---:|---:|
| 6 | Kesin OPT | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 8 | Kesin OPT | 0.3299 | 0.0000 | 0.0000 | 0.3076 |
| 15 | BKS | 0.0137 | 0.7973 | 1.0319 | 2.0746 |
| 30 | BKS | 0.3731 | 14.8553 | 13.8241 | 0.7402 |
| 40 | BKS | 1.1996 | 35.2058 | 32.5715 | 0.5741 |

HDE_Y, 150 eşleşmenin 63'ünde daha iyi, 20'sinde daha kötü, 67'sinde eşittir. Büyük boyutlarda iyileşme sınırlı, n=15 ortalaması daha kötüdür. SA/NEH karşısında genel üstünlük yoktur. [Eşleştirilmiş farklar](sonuclar/scheduling_iyilestirme/eslesmis_farklar.csv), [tam özet](sonuclar/scheduling_iyilestirme/karsilastirma.csv).

![Eşleştirilmiş performans incelemesi](sonuclar/scheduling_iyilestirme/karsilastirma.png)

## Raporlar ve sunum

- [Doğrulama Raporu](raporlar/Dogrulama_Raporu.md): denklem-kod eşlemesi, varsayımlar, RO2, makale/Python tabloları ve denetimler.
- [Proje Raporu](raporlar/Proje_Raporu.md): bilimsel makale düzeni, modeller, uyarlama, deneyler, tartışma ve kaynakça.
- [Proje Sunumu](Proje%20Sunumu/Proje%20Sunumu.pdf): PDF sunum.

## Bilimsel sınırlar

İlk makalede F, V3 payı, genotip, N ve bazı ayrıntılar belirsizdir. Yazar koduyla birebir eşdeğerlik kanıtlanmadı. Benchmarkların n/C/DP optimumu kaynakla eşleşir; yazarların tam dizileri bağımsız doğrulanamadı. İkinci problem verileri aynı dağılımlardan yeni sentetik örneklerdir. **BKS kesin optimum değildir.** Eski knapsack ara SD'leri koşu geçmişlerinden yeniden kurulamıyor. Eski süreler ortak CPU yükünden etkilenmiştir. Yeni süreler de kontrollü hız üstünlüğü veya istatistiksel anlamlılık kanıtı değildir. HDE_Y için bağımsız test kümesi yoktur.

## GitHub paylaşımı ve veri durumu

.gitignore; sanal ortamı, önbellekleri, geçici dosyaları, ön deneme ve ayrıntılı kontrol çıktılarını, yaygın gizli bilgi dosyalarını, kaynak makalelerin PDF'lerini ve ham benchmarkları Git dışında tutar. Yerel kaynaklar korunur. Deney kayıtları, sentetik sıralama verileri, kontrol özeti ve benchmark kaynak kaydı proje içindedir.

[Benchmark aynası](https://github.com/QuDataAI/CONGA) kökünde [MIT lisansı](https://github.com/QuDataAI/CONGA/blob/main/LICENSE) vardır. Üçüncü taraf Pisinger benchmarklarının özgün yeniden dağıtım kapsamı ayrıca doğrulanamadığından ham eşya dosyaları pakete alınmadı. URL, dosya adı ve SHA256 kayıtları korunur. İndirme, paylaşım izninin otomatik kanıtı değildir.

Bu proje için lisans seçilmedi. Kaynakça yukarıdaki DOI bağlantılarında ve raporlardadır.
