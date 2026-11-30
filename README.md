# HDE ile Knapsack ve Tek Makine İş Sıralama

**Hazırlayan:** Hacı Kerem Mermer — Gazi Üniversitesi, Bilgisayar Mühendisliği (3. Sınıf)

**Ders:** Sezgisel Optimizasyon Algoritmaları

Bu proje, HDE algoritmasını 0/1 Knapsack probleminde uygular ve tek makine iş sıralama problemine uyarlayarak UB, NEH ve SA yöntemleriyle karşılaştırır.

## Dosyalar

```text
knapsack.py     HDE, transfer fonksiyonları ve RO2
scheduling.py   İş sıralama modeli ve karşılaştırma yöntemleri
dogrulama.py    Knapsack deneyleri ve kesin çözüm kontrolleri
deneyler.py     İş sıralama deneyleri
raporlar/       Proje ve doğrulama raporları
sonuclar/       Deney verileri, tablolar ve grafikler
Proje sunumu/   Sunum PDF'si
```

## Kurulum ve çalıştırma

Python 3.12 veya üzeri gerekir. Komutları proje ana klasöründe çalıştırın.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe dogrulama.py --veri-indir

.venv\Scripts\python.exe dogrulama.py --kontrol
.venv\Scripts\python.exe scheduling.py --kontrol

.venv\Scripts\python.exe dogrulama.py --cikti sonuclar/knapsack_yeni
.venv\Scripts\python.exe deneyler.py --cikti sonuclar/scheduling_yeni
```

Yeni deneyler için boş bir çıktı klasörü seçin; dolu klasörlerin üzerine yazılmaz. Linux/macOS'ta yorumlayıcı yolu `.venv/bin/python` şeklindedir.

## Sonuç özeti

- **Knapsack:** 240 koşunun 218'inde optimum bulundu.
- **HDE_Y:** Temel HDE ile 150 karşılaştırmada 63 daha iyi, 67 eşit ve 20 daha kötü sonuç elde edildi. Büyük iş sıralama örneklerinde SA ve NEH daha başarılıdır.

İş sıralama verileri sentetiktir. Büyük örneklerde kullanılan BKS kesin optimum değildir. İkinci makalenin 1080 örnekli tam deneyi çalıştırılmamıştır. Ayrıntılı yöntemler, sonuçlar ve bilimsel sınırlılıklar raporlardadır.

## Raporlar ve sunum

- [Proje Raporu](raporlar/Proje_Raporu.md)
- [Doğrulama Raporu](raporlar/Dogrulama_Raporu.md)
- [Proje Sunumu](Proje%20sunumu/23118080769-Sunum.pdf)

## Kaynak makaleler

1. Abdel-Basset ve diğerleri (2024), *Binary metaheuristic algorithms for 0–1 knapsack problems*. [DOI](https://doi.org/10.1016/j.jksuci.2024.102093)
2. Lv ve diğerleri (2024), *Single Machine Scheduling Proportionally Deteriorating Jobs with Ready Times Subject to the Total Weighted Completion Time Minimization*. [DOI](https://doi.org/10.3390/math12040610)
