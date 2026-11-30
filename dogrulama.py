"""Gerçek KP01 benchmarklarında HDE doğrulaması ve Tablo 10 karşılaştırması."""

import argparse
import csv
import hashlib
import itertools
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from knapsack import hde, repair_operator_2

KOK = Path(__file__).resolve().parent
# Bunlar program çıktısı DEĞİL, ilk makalenin Tablo 10 referanslarıdır.
MAKALE = {
    "K110": (9147.00, 0.00), "K120": (11238.00, 0.02),
    "K150": (28852.40, 0.52), "K1100": (54498.60, 2.03),
    "K210": (1512.80, 2.34), "K220": (1634.00, 0.03),
    "K250": (4555.80, 55.87), "K2100": (9050.80, 107.51),
    "K310": (2397.00, 0.32), "K320": (2697.00, 0.03),
    "K350": (7117.00, 1.10), "K3100": (14390.00, 4.34),
}


def kesin_knapsack(karlar, agirliklar, kapasite):
    """Tamsayı kapasitesi için kesin 0/1 dinamik programlama; sadece değer.

    Sağ tarafın kopyalanması aynı eşyanın iki kez alınmasını önler.
    HDE bu fonksiyonu arama sırasında kullanmaz.
    """
    karlar = np.asarray(karlar)
    agirliklar = np.asarray(agirliklar)
    if (karlar.ndim != 1 or karlar.size == 0 or agirliklar.shape != karlar.shape
            or not np.all(np.isfinite(karlar)) or not np.all(np.isfinite(agirliklar))
            or np.ndim(kapasite) != 0 or not np.isfinite(kapasite)
            or not float(kapasite).is_integer() or kapasite < 0
            or np.any(agirliklar <= 0) or np.any(agirliklar != agirliklar.astype(int))
            or np.any(karlar < 0) or np.any(karlar != karlar.astype(int))):
        raise ValueError("DP için negatif olmayan tamsayı kâr/kapasite ve pozitif tamsayı ağırlık gerekir.")
    if sum(map(int, karlar)) > np.iinfo(np.int64).max:
        raise OverflowError("Kâr toplamı DP'nin int64 sayı aralığını aşıyor.")
    tablo = np.zeros(int(kapasite) + 1, dtype=np.int64)
    for kar, agirlik in zip(karlar.astype(int), agirliklar.astype(int)):
        if agirlik <= kapasite:
            tablo[agirlik:] = np.maximum(tablo[agirlik:], tablo[:-agirlik].copy() + kar)
    return int(tablo[-1])


def veri_oku(kayit, veri_klasoru):
    """Yalnız n veri satırını oku; sondaki optimum bitleri algoritmaya verme."""
    yol = Path(veri_klasoru) / kayit["file"]
    if not yol.is_file():
        raise FileNotFoundError(f"{yol.name} eksik. Önce 'python dogrulama.py --veri-indir' çalıştırın.")
    if hashlib.sha256(yol.read_bytes()).hexdigest() != kayit["sha256"]:
        raise ValueError(f"Veri özeti değişmiş: {yol.name}")
    with yol.open(encoding="utf-8") as dosya:
        n, kapasite = map(int, dosya.readline().split())
        veriler = np.array([list(map(int, dosya.readline().split())) for _ in range(n)])
    if n != kayit["n"] or kapasite != kayit["capacity"] or veriler.shape != (n, 2):
        raise ValueError("Benchmark boyutu/kapasitesi kaynak kaydıyla uyuşmuyor.")
    return veriler[:, 0], veriler[:, 1], kapasite


def verileri_indir():
    """Paylaşılmayan ham benchmarkları kaynak URL ve SHA256 ile yerelde edin."""
    klasor = KOK / "sonuclar/veri/knapsack"
    kaynaklar = json.loads((klasor / "kaynaklar.json").read_text(encoding="utf-8"))
    for kayit in kaynaklar:
        yol = klasor / kayit["file"]
        if yol.parent.resolve() != klasor.resolve():
            raise ValueError("Kaynak kaydında beklenmeyen dosya yolu.")
        if yol.exists():
            if hashlib.sha256(yol.read_bytes()).hexdigest() != kayit["sha256"]:
                raise ValueError(f"{yol.name} değişmiş; mevcut dosyanın üzerine yazılmadı.")
        else:
            # İndirilen içerik onaylı özetle eşleşmeden dosyaya kaydedilmez.
            with urlopen(kayit["download_url"], timeout=30) as yanit:
                icerik = yanit.read()
            if hashlib.sha256(icerik).hexdigest() != kayit["sha256"]:
                raise ValueError(f"{yol.name}: indirilen içerik SHA256 ile uyuşmuyor.")
            yol.write_bytes(icerik)
        print(f"{yol.name}: SHA256 doğrulandı", flush=True)


def csv_yaz(yol, satirlar):
    """Deney modüllerinin kullandığı tek CSV yazma yardımcısı."""
    with Path(yol).open("w", newline="", encoding="utf-8-sig") as dosya:
        yazici = csv.DictWriter(dosya, fieldnames=list(satirlar[0]))
        yazici.writeheader()
        yazici.writerows(satirlar)


def kontroller():
    """RO2, FE bütçesi, tekrar üretim ve küçük kesin optimum kontrolleri."""
    if not __debug__:
        raise RuntimeError("Doğruluk kontrolleri -O seçeneğiyle çalıştırılamaz.")
    karlar = [30, 25, 20, 18, 17, 7, 5, 20, 10, 2]
    agirliklar = [[30, 20, 50, 15, 10, 7, 15, 14, 11, 1],
                 [30, 15, 40, 27, 20, 10, 7, 10, 2, 1]]
    cozum = repair_operator_2([0, 1, 0, 1, 1, 0, 0, 1, 1, 0],
                             karlar, agirliklar, [60, 50])
    assert cozum.tolist() == [0, 1, 0, 0, 1, 0, 0, 1, 1, 1]
    assert (np.asarray(agirliklar) @ cozum).tolist() == [56, 48]
    # Hızlı DROP'ta basamak kaybı eskiden 2>1.5 yükünü kabul ediyordu.
    agirliklar_olcekli = np.array([1e16, 1.0, 1.0])
    onarim = repair_operator_2([1, 1, 1], [1, 1, 1], agirliklar_olcekli, 1.5)
    assert onarim @ agirliklar_olcekli <= 1.5
    olcekli = hde([1, 1, 1], agirliklar_olcekli, 1.5, maksimum_degerlendirme=100)
    assert olcekli["deger"] <= 1 and olcekli["agirlik"] <= 1.5
    for p, w in (([1, 100], [1]), ([1], [1, 2]), ([float("nan")], [1])):
        try:
            kesin_knapsack(p, w, 1)
        except ValueError:
            pass
        else:
            raise AssertionError("Geçersiz DP verisi kabul edildi.")
    uretec = np.random.default_rng(91)
    for n in (1, 5, 9, 12):
        p, w = uretec.integers(1, 30, n), uretec.integers(1, 20, n)
        c = int(w.sum() * 0.4)
        optimum = max(np.dot(p, x) for x in itertools.product((0, 1), repeat=n)
                      if np.dot(w, x) <= c)
        assert kesin_knapsack(p, w, c) == optimum
        a = hde(p, w, c, populasyon_boyutu=10, maksimum_degerlendirme=211, tohum=23)
        b = hde(p, w, c, populasyon_boyutu=10, maksimum_degerlendirme=211, tohum=23)
        assert a["deger"] <= optimum and a["agirlik"] <= c
        assert a["deger"] == np.dot(a["cozum"], p)
        assert np.array_equal(a["yakinsama"], b["yakinsama"])
        assert a["degerlendirme"] == 211 and len(a["yakinsama"]) == 211
        assert np.all(np.diff(a["yakinsama"]) >= 0)
    print("Knapsack: RO2, DP/tam tarama, kısıt, FE ve tekrar üretim kontrolleri geçti.")


def dogrulama_calistir(tekrar=20, butce=50000, populasyon=30, tohum=2026,
                       kimlikler=None, cikti=None, olcekleme="denklem"):
    if (any(isinstance(sayi, (bool, np.bool_)) or not isinstance(sayi, (int, np.integer))
            for sayi in (tekrar, butce, populasyon, tohum))
            or tekrar < 1 or populasyon < 5 or butce < populasyon + 2 or tohum < 0
            or olcekleme not in ("denklem", "tablo")):
        raise ValueError("Tam sayı tekrar>=1, N>=5, FE>=N+2, tohum>=0 ve geçerli ölçekleme gerekir.")
    tekrar, butce, populasyon, tohum = map(int, (tekrar, butce, populasyon, tohum))
    if kimlikler is not None and (not kimlikler or len(set(kimlikler)) != len(kimlikler)
                                  or set(kimlikler) - set(MAKALE)):
        raise ValueError("Tekrarsız ve boş olmayan Tablo 10 kimlikleri gerekir.")
    veri_klasoru = KOK / "sonuclar/veri/knapsack"
    kaynaklar = json.loads((veri_klasoru / "kaynaklar.json").read_text(encoding="utf-8"))
    secilenler = [k for k in kaynaklar if kimlikler is None or k["paper_id"] in kimlikler]
    if not secilenler:
        raise ValueError("Çalıştırılacak benchmark bulunamadı.")
    cikti = (Path(cikti) if cikti else KOK / "sonuclar/knapsack").resolve()
    if cikti.is_relative_to((KOK / "Makaleler").resolve()):
        raise ValueError("Makaleler klasörüne sonuç yazılamaz.")
    if cikti.exists() and any(cikti.iterdir()):
        raise ValueError("Çıktı klasörü dolu. Eski sonuçları korumak için yeni --cikti seçin.")
    cikti.mkdir(parents=True, exist_ok=True)
    ayarlar = {"calisma_durumu": "tamamlanmadi", "baslangic_UTC": datetime.now(timezone.utc).isoformat(),
               "problemler": [k["paper_id"] for k in secilenler],
               "tekrar": tekrar, "FE": butce, "N": populasyon, "Cr": 0.3,
               "F": olcekleme, "TF": "aday basina 8 TF arasindan uniform; V3 payi x varsayimi",
               "temel_tohum": tohum, "python": platform.python_version(),
               "numpy": np.__version__, "matplotlib": matplotlib.__version__,
               "platform": platform.platform(), "islemci": platform.processor(),
               "kod_sha256": {ad: hashlib.sha256((KOK / ad).read_bytes()).hexdigest()
                              for ad in ("knapsack.py", "dogrulama.py")},
               "veri_sha256": {k["paper_id"]: k["sha256"] for k in secilenler},
               "FE_tanimi": "Baslangic N + ham aday + RO2 sonrasi; optimumda erken durma yok",
               "yakinsama_kaydi": "En fazla501 gercek FE noktasinda kosu bazli degerler ve bunlarin ortalama/SD ozeti",
               "sinir": "N, TF sikligi/V3 payi, sifir payda, ceza ve genotip belirsiz; F tablosu denklemlerle celisiyor.",
               "sure": "Duvar saati; ortak FE esit sure degildir. Dis CPU yuku denetlenmiyor; hiz ustunlugu kaniti degil.",
               "veri": "Gercek benchmark aynasi; n/C/DP optimumu Tablo4 ile eslesiyor; yazarlarin tam dizileri ve ham kosulari dogrulanamadi."}
    (cikti / "ayarlar.json").write_text(json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8")
    # Önceki bir koşunun grafikleri yeni/yarım CSV'lerle karışmasın.
    for ad in ("ham_kosular.csv", "karsilastirma.csv", "yakinsama.csv", "yakinsama_kosular.csv",
               "yakinsama.png", "makale_karsilastirma.png"):
        (cikti / ad).unlink(missing_ok=True)
    ham, ozet, yakin_satira, yakin_kosular = [], [], [], []
    fig, eksenler = plt.subplots(1, 2, figsize=(13, 4.5))
    for sira, kayit in enumerate(kaynaklar):
        kimlik = kayit["paper_id"]
        if kimlikler and kimlik not in kimlikler:
            continue
        p, w, c = veri_oku(kayit, veri_klasoru)
        optimum = kesin_knapsack(p, w, c)
        if optimum != kayit["paper_optimum"]:
            raise ValueError(f"{kimlik}: DP optimumu makale referansıyla uyuşmuyor.")
        kosular, egriler = [], []
        noktalar = np.unique(np.linspace(1, butce, min(501, butce), dtype=int))
        for tekrar_no in range(tekrar):
            kosu_tohumu = tohum + sira * 10000 + tekrar_no
            sonuc = hde(p, w, c, populasyon, butce, tohum=kosu_tohumu, olcekleme=olcekleme)
            if (sonuc["agirlik"] > c or sonuc["deger"] > optimum
                    or sonuc["deger"] != float(p @ sonuc["cozum"])
                    or sonuc["degerlendirme"] != butce):
                raise ArithmeticError(f"{kimlik}: çözüm, optimum veya FE denetimi başarısız.")
            satir = {"problem": kimlik, "n": len(p), "tekrar": tekrar_no + 1,
                     "tohum": kosu_tohumu, "deger": sonuc["deger"], "optimum": optimum,
                     "sapma_yuzde": 100 * (optimum - sonuc["deger"]) / optimum,
                     "sure_s": sonuc["sure"], "FE": sonuc["degerlendirme"],
                     "agirlik": sonuc["agirlik"], "kapasite": c,
                     "cozum": "".join(map(str, sonuc["cozum"].tolist()))}
            ham.append(satir)
            kosular.append(satir)
            egriler.append(sonuc["yakinsama"][noktalar - 1])
            for fe, deger in zip(noktalar, egriler[-1]):
                yakin_kosular.append({"problem": kimlik, "tekrar": tekrar_no + 1,
                    "tohum": kosu_tohumu, "FE": int(fe), "deger": float(deger)})
        degerler = np.array([r["deger"] for r in kosular])
        ortalama = float(degerler.mean())
        ozet.append({"problem": kimlik, "n": len(p), "tekrar": tekrar,
                     "optimum_DP": optimum, "en_iyi": float(degerler.max()),
                     "ortalama": ortalama,
                     "std_ornek": float(degerler.std(ddof=1)) if tekrar > 1 else "",
                     "ortalama_sure_s": float(np.mean([r["sure_s"] for r in kosular])),
                     "ortalama_sapma_yuzde": 100 * (optimum - ortalama) / optimum,
                     "makale_HDE_ortalama_Tablo10": MAKALE[kimlik][0],
                     "makale_HDE_sure_s_Tablo10": MAKALE[kimlik][1],
                     "ortalama_eksi_makale": ortalama - MAKALE[kimlik][0],
                     "kaynak": "Gercek benchmark aynasi; Tablo4 n/C/F* eslesiyor"})
        egriler = np.asarray(egriler)
        ort_egrisi = egriler.mean(axis=0)
        std_egrisi = egriler.std(axis=0, ddof=1) if tekrar > 1 else np.zeros(len(noktalar))
        for fe, ort, std in zip(noktalar, ort_egrisi, std_egrisi):
            yakin_satira.append({"problem": kimlik, "FE": int(fe), "ortalama": float(ort),
                                 "std_ornek": float(std) if tekrar > 1 else ""})
        sapma_egrisi = 100 * (optimum - ort_egrisi) / optimum
        renk = plt.get_cmap("tab20")(sira)
        eksenler[0].plot(noktalar, sapma_egrisi, label=kimlik, color=renk)
        yakin = noktalar >= max(populasyon + 2, butce // 100)
        eksenler[1].plot(noktalar[yakin], sapma_egrisi[yakin], label=kimlik, color=renk)
        # Her problem bitince gerçek ham koşuları kaydet.
        csv_yaz(cikti / "ham_kosular.csv", ham)
        csv_yaz(cikti / "karsilastirma.csv", ozet)
        csv_yaz(cikti / "yakinsama_kosular.csv", yakin_kosular)
        print(f"{kimlik}: ort={ortalama:.3f}, optimum={optimum}, tekrar={tekrar}", flush=True)
    for eksen, baslik in zip(eksenler, ("Başlangıç dahil", "Başlangıç sonrasına yakın bakış")):
        eksen.set(xlabel="Amaç fonksiyonu değerlendirmesi (FE)",
                  ylabel="Optimumdan ortalama sapma (%)", title=baslik)
        eksen.grid(alpha=0.25)
    eksenler[0].legend(ncol=3, fontsize=8)
    fig.suptitle(f"HDE yeniden gerçekleştirmesi / F={olcekleme} / {tekrar} koşu / {butce} FE")
    fig.tight_layout()
    fig.savefig(cikti / "yakinsama.png", dpi=180)
    plt.close(fig)
    csv_yaz(cikti / "yakinsama.csv", yakin_satira)
    fig, eksen = plt.subplots(figsize=(11, 4.5))
    x = np.arange(len(ozet))
    eksen.bar(x - 0.18, [r["ortalama_sapma_yuzde"] for r in ozet], 0.36,
              label=f"Python HDE (F={olcekleme}, gerçek koşular)")
    eksen.bar(x + 0.18, [100 * (r["optimum_DP"] - r["makale_HDE_ortalama_Tablo10"]) / r["optimum_DP"]
                         for r in ozet], 0.36, label="Makale Tablo 10 (referans)")
    eksen.set(xticks=x, xticklabels=[r["problem"] for r in ozet], ylabel="Optimumdan ortalama sapma (%)",
              title="HDE karşılaştırması - uygulama belirsizlikleri Doğrulama Raporu'nda")
    eksen.legend()
    eksen.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(cikti / "makale_karsilastirma.png", dpi=180)
    plt.close(fig)
    ayarlar["calisma_durumu"] = "tamamlandi"
    ayarlar["bitis_UTC"] = datetime.now(timezone.utc).isoformat()
    (cikti / "ayarlar.json").write_text(json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8")
    return ozet


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kontrol", action="store_true", help="Kısa doğruluk kontrolleri ve çıkış")
    parser.add_argument("--veri-indir", action="store_true", help="Benchmarkları kaynak URL'lerden edin ve SHA256 doğrula")
    parser.add_argument("--tekrar", type=int, default=20)
    parser.add_argument("--butce", type=int, default=50000)
    parser.add_argument("--populasyon", type=int, default=30)
    parser.add_argument("--tohum", type=int, default=2026)
    parser.add_argument("--problemler", nargs="+", choices=list(MAKALE))
    parser.add_argument("--cikti", type=Path)
    parser.add_argument("--olcekleme", choices=("denklem", "tablo"), default="denklem")
    args = parser.parse_args()
    if args.veri_indir:
        verileri_indir()
    elif args.kontrol:
        kontroller()
    else:
        dogrulama_calistir(args.tekrar, args.butce, args.populasyon, args.tohum,
                           args.problemler, args.cikti, args.olcekleme)
