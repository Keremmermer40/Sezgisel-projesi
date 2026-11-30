"""İş sıralama deneyleri: HDE uyarlaması, makaledeki UB/NEH/SA ve kesin tarama."""

import argparse
import csv
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from dogrulama import csv_yaz
from scheduling import ub, neh, sa, hde_scheduling, kesin_cozum, schedule_degerlendir

KOK = Path(__file__).resolve().parent
B_ARALIKLARI = ((0.05, 0.10), (0.10, 0.15), (0.05, 0.15))
R_ARALIKLARI = ((1, 50), (50, 100), (1, 100))


def deneyleri_calistir(boyutlar=(6, 8, 15, 30, 40), ornek_sayisi=2, tekrar=5,
                       butce=4000, populasyon=30, tohum=2026,
                       tam_kombinasyon=False, cikti=None):
    """Örnekler ve tohumlar kaydedilir; orijinal makale verisi iddiası yoktur.

    butce=0: her n için makalenin SA adım sayısı 1000*n + UB'nin 4 FE'si.
    HDE aynı toplam FE'yi kullanır. Deterministik UB ve NEH birer kez çalışır.
    """
    boyutlar = list(boyutlar)
    if (not boyutlar or any(isinstance(sayi, (bool, np.bool_))
            or not isinstance(sayi, (int, np.integer))
            for sayi in [*boyutlar, ornek_sayisi, tekrar, butce, populasyon, tohum])
            or len(set(boyutlar)) != len(boyutlar) or any(n < 2 for n in boyutlar)
            or ornek_sayisi < 1 or tekrar < 1 or populasyon < 5 or butce < 0 or tohum < 0):
        raise ValueError("Tekrarsız tam sayı n>=2, örnek/tekrar>=1, N>=5, bütçe/tohum>=0 gerekir.")
    boyutlar = list(map(int, boyutlar))
    ornek_sayisi, tekrar, butce, populasyon, tohum = map(
        int, (ornek_sayisi, tekrar, butce, populasyon, tohum))
    if any((butce or 1000 * n + 4) < max(populasyon + 5, 4 + sum(range(2, n + 1)))
           for n in boyutlar):
        raise ValueError("Bütçe HDE başlangıcını ve NEH tek geçişini karşılamalıdır.")
    cikti = (Path(cikti) if cikti else KOK / "sonuclar/scheduling").resolve()
    if cikti.is_relative_to((KOK / "Makaleler").resolve()):
        raise ValueError("Makaleler klasörüne sonuç yazılamaz.")
    if cikti.exists() and any(cikti.iterdir()):
        raise ValueError("Çıktı klasörü dolu. Eski sonuçları korumak için yeni --cikti seçin.")
    birlesimler = ([(i, j) for i in range(3) for j in range(3)] if tam_kombinasyon
                   else [(0, 0), (1, 1), (2, 2)])
    cikti.mkdir(parents=True, exist_ok=True)
    ayarlar = {"calisma_durumu": "tamamlanmadi", "baslangic_UTC": datetime.now(timezone.utc).isoformat(),
        "boyutlar": boyutlar, "ornek_sayisi": ornek_sayisi, "tekrar": tekrar,
        "butce": butce if butce else "1000*n+4", "N": populasyon, "Cr": .3,
        "F": "Denklem14-15; sifir paydada0", "t0": 1, "temel_tohum": tohum,
        "b_araliklari": B_ARALIKLARI, "r_araliklari": R_ARALIKLARI,
        "birlesimler_0_tabanli": birlesimler, "w": "Tamsayi uniform[1,10]",
        "veri": "Yeni sentetik ornekler; makalenin ozgun ham verileri degil",
        "adil_butce": "HDE/SA ayni tam FE, UB dahil; esit duvar suresi iddiasi yok. UB/NEH deterministik tek gecis.",
        "sure": "Tek surecte sirayla; dis CPU yuku denetlenmiyor, kontrollu hiz deneyi degil.",
        "SA": "PI, exp(-k*delta), eta=1; butce0 ise makalenin1000*n adimi",
        "kesin": "n<=8 icin n! tam tarama; daha buyuk n icin BKS optimum degil",
        "std": "Tek ornekte kosular arasi ddof1; boyut ozetinde ornekler arasi ayri std",
        "kod_sha256": {ad: hashlib.sha256((KOK / ad).read_bytes()).hexdigest()
                       for ad in ("knapsack.py", "dogrulama.py", "scheduling.py", "deneyler.py")},
        "python": platform.python_version(), "numpy": np.__version__,
        "matplotlib": matplotlib.__version__, "platform": platform.platform(),
        "islemci": platform.processor()}
    (cikti / "ayarlar.json").write_text(json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8")
    for ad in ("ham_kosular.csv", "karsilastirma.csv", "ornekler.csv", "kesin_cozumler.csv",
               "yakinsama.csv", "boyut_ozeti.csv", "yakinsama.png", "karsilastirma.png"):
        (cikti / ad).unlink(missing_ok=True)
    ham, ozet, ornek_satirlari, kesin_satirlari, yakin_satirlari = [], [], [], [], []
    # Grafik için her n/yöntem grubunun örnek ve tekrar eğrileri.
    grup_egrileri = {}
    for n in boyutlar:
        fe_butcesi = butce or 1000 * n + 4
        for b_no, r_no in birlesimler:
            for ornek_no in range(ornek_sayisi):
                kimlik = f"n{n}_b{b_no + 1}_r{r_no + 1}_o{ornek_no + 1}"
                # Boyut/dağılım seçimi değişse de bu örneğin tohumu değişmez.
                veri_tohumu = int(np.random.SeedSequence(
                    [tohum, n, b_no, r_no, ornek_no]).generate_state(1)[0])
                uretec = np.random.default_rng(veri_tohumu)
                b = uretec.uniform(*B_ARALIKLARI[b_no], n)
                r = uretec.integers(R_ARALIKLARI[r_no][0], R_ARALIKLARI[r_no][1] + 1, n)
                w = uretec.integers(1, 11, n)
                for is_no in range(n):
                    ornek_satirlari.append({"ornek": kimlik, "veri_tohumu": veri_tohumu,
                        "n": n, "b_aralik": str(B_ARALIKLARI[b_no]),
                        "r_aralik": str(R_ARALIKLARI[r_no]), "is_no": is_no,
                        "b": float(b[is_no]), "r": int(r[is_no]), "w": int(w[is_no]),
                        "t0": 1, "veri_turu": "Sentetik; makale dagilimindan yeni ornek"})
                kesin = kesin_cozum(b, r, w) if n <= 8 else None
                if kesin:
                    kesin_satirlari.append({"ornek": kimlik, "n": n, "optimum": kesin["deger"],
                        "sure_s": kesin["sure"], "FE": kesin["degerlendirme"],
                        "cozum": " ".join(map(str, kesin["cozum"].tolist())),
                        "yontem": "Tum permutasyonlar; makalenin BB algoritmasi degil"})
                kosular = [("UB", 1, None, ub(b, r, w)), ("NEH", 1, None, neh(b, r, w))]
                for tekrar_no in range(tekrar):
                    kosu_tohumu = int(np.random.SeedSequence(
                        [tohum, n, b_no, r_no, ornek_no, tekrar_no, 1]).generate_state(1)[0])
                    # İşlem sırası dönüşümlü; aynı örnekte iki yönteme aynı FE.
                    yontemler = ("HDE", "SA") if tekrar_no % 2 == 0 else ("SA", "HDE")
                    for yontem in yontemler:
                        if yontem == "HDE":
                            sonuc = hde_scheduling(b, r, w, populasyon_boyutu=populasyon,
                                maksimum_degerlendirme=fe_butcesi, tohum=kosu_tohumu)
                        else:
                            sonuc = sa(b, r, w, tohum=kosu_tohumu,
                                iterasyon=fe_butcesi - 4, maksimum_degerlendirme=fe_butcesi)
                        if (sonuc["degerlendirme"] != fe_butcesi
                                or len(sonuc["yakinsama"]) != fe_butcesi
                                or not np.all(np.isfinite(sonuc["yakinsama"]))
                                or np.any(np.diff(sonuc["yakinsama"]) > 1e-8)):
                            raise ArithmeticError("FE veya yakınsama denetimi başarısız.")
                        kosular.append((yontem, tekrar_no + 1, kosu_tohumu, sonuc))
                # BKS aynı örnekte bütün yöntemlerin bulduğu en iyi değerdir.
                # Kesin çözüm varsa bunun yerine kanıtlanmış optimum kullanılır.
                bks = min(sonuc["deger"] for _, _, _, sonuc in kosular)
                referans = kesin["deger"] if kesin else bks
                referans_turu = "Kesin optimum" if kesin else "Bu deneydeki en iyi bilinen (BKS)"
                noktalar = np.unique(np.linspace(1, fe_butcesi, min(251, fe_butcesi), dtype=int))
                for yontem, tekrar_no, kosu_tohumu, sonuc in kosular:
                    sira = sonuc["cozum"]
                    # Her üretilen çözümü ayrı, kısıt denetimli amaçla doğrula.
                    kontrol_degeri = schedule_degerlendir(sira, b, r, w)
                    if (not np.isclose(kontrol_degeri, sonuc["deger"], rtol=1e-12, atol=1e-9)
                            or sonuc["deger"] < referans - 1e-7):
                        raise ArithmeticError("Amaç değeri veya OPT/BKS denetimi başarısız.")
                    ham.append({"ornek": kimlik, "n": n, "b_no": b_no + 1,
                        "r_no": r_no + 1, "yontem": yontem, "tekrar": tekrar_no,
                        "tohum": kosu_tohumu if kosu_tohumu is not None else "",
                        "TWCT": sonuc["deger"], "sure_s": sonuc["sure"],
                        "FE": sonuc["degerlendirme"], "referans": referans,
                        "referans_turu": referans_turu, "oran": sonuc["deger"] / referans,
                        "bagil_sapma_yuzde": 100 * max(0.0, sonuc["deger"] - referans) / referans,
                        "optimum": kesin["deger"] if kesin else "",
                        "BKS": bks, "cozum": " ".join(map(str, sira.tolist()))})
                    if yontem in ("HDE", "SA"):
                        degerler = sonuc["yakinsama"][noktalar - 1]
                        bagil = 100 * np.maximum(0.0, degerler - referans) / referans
                        grup_egrileri.setdefault((n, yontem), []).append(bagil)
                        for fe, deger, sapma in zip(noktalar, degerler, bagil):
                            yakin_satirlari.append({"ornek": kimlik, "n": n, "yontem": yontem,
                                "tekrar": tekrar_no, "FE": int(fe), "TWCT": float(deger),
                                "bagil_sapma_yuzde": float(sapma), "referans_turu": referans_turu})
                for yontem in ("UB", "NEH", "HDE", "SA"):
                    satirlar = [s for s in ham if s["ornek"] == kimlik and s["yontem"] == yontem]
                    degerler = np.array([s["TWCT"] for s in satirlar])
                    ozet.append({"ornek": kimlik, "n": n, "b_no": b_no + 1, "r_no": r_no + 1,
                        "yontem": yontem, "kosu_sayisi": len(satirlar),
                        "en_iyi": float(degerler.min()), "ortalama": float(degerler.mean()),
                        "std_ornek": float(degerler.std(ddof=1)) if len(satirlar) > 1 else "",
                        "ortalama_sure_s": float(np.mean([s["sure_s"] for s in satirlar])),
                        "ortalama_FE": float(np.mean([s["FE"] for s in satirlar])),
                        "referans": referans, "referans_turu": referans_turu,
                        "ortalama_oran": float(max(1.0, degerler.mean() / referans)),
                        "ortalama_sapma_yuzde": float(100 * max(0.0, degerler.mean() - referans) / referans)})
                csv_yaz(cikti / "ham_kosular.csv", ham)
                csv_yaz(cikti / "karsilastirma.csv", ozet)
                csv_yaz(cikti / "ornekler.csv", ornek_satirlari)
                print(f"{kimlik}: HDE={min(s[3]['deger'] for s in kosular if s[0]=='HDE'):.4f}, "
                      f"SA={min(s[3]['deger'] for s in kosular if s[0]=='SA'):.4f}, {referans_turu}", flush=True)
    csv_yaz(cikti / "yakinsama.csv", yakin_satirlari)
    if kesin_satirlari:
        csv_yaz(cikti / "kesin_cozumler.csv", kesin_satirlari)
    grup_ozeti = []
    for n in boyutlar:
        for yontem in ("UB", "NEH", "HDE", "SA"):
            satirlar = [s for s in ozet if s["n"] == n and s["yontem"] == yontem]
            sapmalar = np.array([s["ortalama_sapma_yuzde"] for s in satirlar])
            grup_ozeti.append({"n": n, "yontem": yontem, "ornek_sayisi": len(satirlar),
                "referans_turu": satirlar[0]["referans_turu"],
                "ortalama_bagil_sapma_yuzde": float(sapmalar.mean()),
                "ornekler_arasi_sapma_std": float(sapmalar.std(ddof=1)) if len(satirlar) > 1 else "",
                "ortalama_sure_s": float(np.mean([s["ortalama_sure_s"] for s in satirlar])),
                "ortalama_FE": float(np.mean([s["ortalama_FE"] for s in satirlar]))})
    csv_yaz(cikti / "boyut_ozeti.csv", grup_ozeti)
    fig, eksenler = plt.subplots(1, len(boyutlar), figsize=(max(8, 3.4 * len(boyutlar)), 4), squeeze=False)
    for eksen, n in zip(eksenler[0], boyutlar):
        fe_butcesi = butce or 1000 * n + 4
        noktalar = np.unique(np.linspace(1, fe_butcesi, min(251, fe_butcesi), dtype=int))
        for yontem, renk in (("HDE", "#0f766e"), ("SA", "#c55a11")):
            egriler = np.asarray(grup_egrileri[(n, yontem)])
            eksen.plot(noktalar, egriler.mean(axis=0), label=yontem, color=renk)
        eksen.set(title=f"n={n} / {'OPT' if n <= 8 else 'BKS'}", xlabel="FE")
        eksen.grid(alpha=.25)
        eksen.legend()
    eksenler[0, 0].set_ylabel("Referanstan ortalama sapma (%)")
    fig.suptitle("HDE uyarlaması ve SA - aynı FE bütçesi, yeni sentetik örnekler")
    fig.tight_layout()
    fig.savefig(cikti / "yakinsama.png", dpi=180)
    plt.close(fig)
    fig, eksenler = plt.subplots(1, 2, figsize=(12, 4.5))
    x = np.arange(len(boyutlar))
    for no, yontem in enumerate(("UB", "NEH", "HDE", "SA")):
        satirlar = [s for s in grup_ozeti if s["yontem"] == yontem]
        eksenler[0].bar(x + (no - 1.5) * .2, [s["ortalama_bagil_sapma_yuzde"] for s in satirlar],
                        width=.2, label=yontem)
        eksenler[1].plot(boyutlar, [s["ortalama_sure_s"] for s in satirlar], "o-", label=yontem)
    eksenler[0].set(xticks=x, xticklabels=[f"{n}\n{'OPT' if n<=8 else 'BKS'}" for n in boyutlar],
                    xlabel="İş sayısı / referans", ylabel="Ortalama bağıl sapma (%)")
    eksenler[1].set(xlabel="İş sayısı", ylabel="Ortalama çalışma süresi (s)", yscale="log")
    for eksen in eksenler:
        eksen.legend()
        eksen.grid(axis="y", alpha=.25)
    fig.suptitle("UB, NEH, HDE uyarlaması ve SA - yeni sentetik örnekler")
    fig.tight_layout()
    fig.savefig(cikti / "karsilastirma.png", dpi=180)
    plt.close(fig)
    ayarlar["calisma_durumu"] = "tamamlandi"
    ayarlar["bitis_UTC"] = datetime.now(timezone.utc).isoformat()
    ayarlar["ornekler_sha256"] = hashlib.sha256((cikti / "ornekler.csv").read_bytes()).hexdigest()
    (cikti / "ayarlar.json").write_text(json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8")
    return grup_ozeti


def performans_grafikleri(cikti):
    """Yeni karşılaştırmanın grafiklerini saklanan CSV'lerden yeniden çiz."""
    cikti = Path(cikti)
    with (cikti / "boyut_ozeti.csv").open(encoding="utf-8-sig", newline="") as dosya:
        ozet = list(csv.DictReader(dosya))
    with (cikti / "yakinsama.csv").open(encoding="utf-8-sig", newline="") as dosya:
        yakin = list(csv.DictReader(dosya))
    boyutlar = list(dict.fromkeys(int(s["n"]) for s in ozet))
    renkler = {"UB": "#666666", "NEH": "#2166ac", "HDE": "#007f78",
               "HDE_Y": "#7b3fb2", "SA": "#d46717"}
    fig, eksen = plt.subplots(figsize=(12, 5))
    x = np.arange(len(boyutlar))
    for no, ad in enumerate(renkler):
        satirlar = [s for s in ozet if s["yontem"] == ad]
        eksen.bar(x + (no - 2) * .16,
                  [float(s["ortalama_sapma_yuzde"]) for s in satirlar],
                  width=.16, label=ad, color=renkler[ad])
    eksen.set(xticks=x, xticklabels=boyutlar, xlabel="İş sayısı",
              ylabel="OPT/BKS'ye ortalama sapma (%)",
              title="Eşleştirilmiş deney: aynı veri, tohum ve FE")
    eksen.legend(ncol=5)
    eksen.grid(axis="y", alpha=.25)
    fig.tight_layout()
    fig.savefig(cikti / "karsilastirma.png", dpi=240)
    plt.close(fig)
    fig, eksenler = plt.subplots(1, len(boyutlar),
        figsize=(max(8, 3.4 * len(boyutlar)), 4), squeeze=False)
    for eksen, n in zip(eksenler[0], boyutlar):
        for ad in ("HDE", "HDE_Y", "SA"):
            satirlar = [s for s in yakin if int(s["n"]) == n and s["yontem"] == ad]
            noktalar = list(dict.fromkeys(int(s["FE"]) for s in satirlar))
            ortalama = [np.mean([float(s["sapma_yuzde"]) for s in satirlar
                                if int(s["FE"]) == fe]) for fe in noktalar]
            eksen.plot(noktalar, ortalama, label=ad, color=renkler[ad])
        eksen.set(title=f"n={n}", xlabel="FE", ylabel="Ortalama sapma (%)")
        eksen.legend()
        eksen.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(cikti / "yakinsama.png", dpi=240)
    plt.close(fig)


def performans_incelemesi(kaynak=None, cikti=None):
    """Kayıtlı örnek/tohum/FE ile HDE, HDE_Y ve SA'yı yeniden eşleştir.

    HDE_Y yalnız yerel ekleme aramasını değiştirir. Eski sonuçlara dokunulmaz.
    Bu aynı örnekler üzerinde bir yöntem incelemesidir, bağımsız test değildir.
    """
    kaynak = (Path(kaynak) if kaynak else KOK / "sonuclar/scheduling").resolve()
    cikti = (Path(cikti) if cikti else KOK / "sonuclar/scheduling_iyilestirme").resolve()
    if cikti == kaynak or cikti.is_relative_to((KOK / "Makaleler").resolve()):
        raise ValueError("Kaynak sonuçların veya Makaleler klasörünün üzerine yazılamaz.")
    if cikti.exists() and any(cikti.iterdir()):
        raise ValueError("Çıktı klasörü dolu. Eski sonuçları korumak için yeni --cikti seçin.")
    with (kaynak / "ornekler.csv").open(encoding="utf-8-sig", newline="") as dosya:
        isler = list(csv.DictReader(dosya))
    with (kaynak / "ham_kosular.csv").open(encoding="utf-8-sig", newline="") as dosya:
        eski_kosular = list(csv.DictReader(dosya))
    eski_ayarlar = json.loads((kaynak / "ayarlar.json").read_text(encoding="utf-8"))
    kimlikler = list(dict.fromkeys(s["ornek"] for s in isler))
    cikti.mkdir(parents=True, exist_ok=True)
    ayarlar = {"calisma_durumu": "tamamlanmadi", "kaynak": kaynak.relative_to(KOK).as_posix(),
        "ornek_sayisi": len(kimlikler), "N": eski_ayarlar["N"], "Cr": eski_ayarlar["Cr"],
        "F": "Denklem14-15", "yontemler": ["UB", "NEH", "HDE", "HDE_Y", "SA"],
        "HDE_Y": "Kabul edilmiş bireyden rastgele bir işi çıkar; diğer bütün ekleme konumlarını aynı FE içinde dene",
        "protokol": "Kayıtlı bütün HDE tohumları ve FE bütçeleri; HDE/HDE_Y/SA aynı örnek ve bütçe, dönüşümlü sıra",
        "sinir": "Aynı verilerde yöntem geliştirme; bağımsız test ve istatistiksel üstünlük kanıtı değil. BKS optimum değil.",
        "sure": "Yeni yöntemler tek süreçte sırayla ölçülür; dış sistem yükü kontrol edilmiyor",
        "python": platform.python_version(), "numpy": np.__version__, "matplotlib": matplotlib.__version__,
        "kod_sha256": {ad: hashlib.sha256((KOK / ad).read_bytes()).hexdigest()
                       for ad in ("knapsack.py", "dogrulama.py", "scheduling.py", "deneyler.py")},
        "ornekler_sha256": hashlib.sha256((kaynak / "ornekler.csv").read_bytes()).hexdigest()}
    (cikti / "ayarlar.json").write_text(json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8")
    (cikti / "ornekler.csv").write_bytes((kaynak / "ornekler.csv").read_bytes())
    ham, ozet, eslesmis, yakin, tani = [], [], [], [], []
    for ornek_no, kimlik in enumerate(kimlikler):
        veri = sorted([s for s in isler if s["ornek"] == kimlik], key=lambda s: int(s["is_no"]))
        n = len(veri)
        if [int(s["is_no"]) for s in veri] != list(range(n)):
            raise ValueError("Kaynak örnekte eksik veya yinelenen iş var.")
        b, r, w = (np.array([float(s[alan]) for s in veri]) for alan in ("b", "r", "w"))
        t0 = float(veri[0]["t0"])
        eski = [s for s in eski_kosular if s["ornek"] == kimlik]
        tohumlar = [s for s in eski if s["yontem"] == "HDE"]
        if not tohumlar or len({s["tohum"] for s in tohumlar}) != len(tohumlar):
            raise ValueError("Kaynakta geçerli, tekrarsız HDE koşuları gerekir.")
        kosular = [("UB", 1, None, ub(b, r, w, t0)), ("NEH", 1, None, neh(b, r, w, t0))]
        for tekrar_no, onceki in enumerate(tohumlar):
            tohum, butce = int(onceki["tohum"]), int(onceki["FE"])
            adlar = ["HDE", "HDE_Y", "SA"]
            kaydirma = (ornek_no + tekrar_no) % len(adlar)
            for ad in adlar[kaydirma:] + adlar[:kaydirma]:
                if ad == "SA":
                    sonuc = sa(b, r, w, t0, tohum, iterasyon=butce - 4, maksimum_degerlendirme=butce)
                else:
                    sonuc = hde_scheduling(b, r, w, t0, eski_ayarlar["N"], butce,
                        cr=eski_ayarlar["Cr"], tohum=tohum, iyilestirme=(ad == "HDE_Y"), tanilama=True)
                if (sonuc["degerlendirme"] != butce or len(sonuc["yakinsama"]) != butce
                        or np.any(np.diff(sonuc["yakinsama"]) > 1e-8)
                        or not np.isclose(schedule_degerlendir(sonuc["cozum"], b, r, w, t0), sonuc["deger"])):
                    raise ArithmeticError("Eşleştirilmiş deneyde amaç, bütçe veya yakınsama hatası.")
                if ad == "HDE" and (not np.isclose(sonuc["deger"], float(onceki["TWCT"]), rtol=1e-12)
                        or sonuc["cozum"].tolist() != list(map(int, onceki["cozum"].split()))):
                    raise ArithmeticError("Temel HDE eski kayıtla eşleşmedi; yöntem değişikliği gizlenmedi.")
                kosular.append((ad, int(onceki["tekrar"]), tohum, sonuc))
                for satir in sonuc.get("tanilama", []):
                    tani.append({"ornek": kimlik, "n": n, "yontem": ad, "tekrar": int(onceki["tekrar"]), **satir})
        optimum = eski[0]["optimum"]
        referans = float(optimum) if optimum else min(s[3]["deger"] for s in kosular)
        ref_turu = "Kesin optimum" if optimum else "Bu karşılaştırmanın BKS'si"
        for ad, tekrar_no, tohum, sonuc in kosular:
            ham.append({"ornek": kimlik, "n": n, "yontem": ad, "tekrar": tekrar_no,
                "tohum": tohum if tohum is not None else "", "TWCT": sonuc["deger"],
                "sure_s": sonuc["sure"], "FE": sonuc["degerlendirme"], "referans": referans,
                "referans_turu": ref_turu, "optimum": optimum,
                "sapma_yuzde": 100 * max(0., sonuc["deger"] - referans) / referans,
                "cozum": " ".join(map(str, sonuc["cozum"].tolist()))})
            if ad in ("HDE", "HDE_Y", "SA"):
                noktalar = np.unique(np.linspace(1, sonuc["degerlendirme"], 251, dtype=int))
                for fe in noktalar:
                    deger = float(sonuc["yakinsama"][fe - 1])
                    yakin.append({"ornek": kimlik, "n": n, "yontem": ad, "tekrar": tekrar_no,
                        "FE": int(fe), "TWCT": deger, "sapma_yuzde": 100 * max(0., deger - referans) / referans})
        for ad in ("UB", "NEH", "HDE", "HDE_Y", "SA"):
            satirlar = [s for s in ham if s["ornek"] == kimlik and s["yontem"] == ad]
            degerler = np.array([s["TWCT"] for s in satirlar])
            ozet.append({"ornek": kimlik, "n": n, "yontem": ad, "kosu_sayisi": len(satirlar),
                "en_iyi": float(degerler.min()), "ortalama": float(degerler.mean()),
                "std_ornek": float(degerler.std(ddof=1)) if len(satirlar) > 1 else "",
                "ortalama_sure_s": float(np.mean([s["sure_s"] for s in satirlar])),
                "ortalama_FE": float(np.mean([s["FE"] for s in satirlar])),
                "referans_turu": ref_turu, "referans": referans,
                "ortalama_sapma_yuzde": 100 * max(0., float(degerler.mean()) - referans) / referans})
        for s in [s for s in ham if s["ornek"] == kimlik and s["yontem"] == "HDE"]:
            yeni = next(t for t in ham if t["ornek"] == kimlik and t["yontem"] == "HDE_Y" and t["tohum"] == s["tohum"])
            fark = s["TWCT"] - yeni["TWCT"]
            eslesmis.append({"ornek": kimlik, "n": n, "tohum": s["tohum"], "FE": s["FE"],
                "HDE": s["TWCT"], "HDE_Y": yeni["TWCT"], "iyilesme_yuzde": 100 * fark / s["TWCT"],
                "sonuc": "HDE_Y daha iyi" if fark > 1e-8 else "HDE_Y daha kötü" if fark < -1e-8 else "Eşit"})
        csv_yaz(cikti / "ham_kosular.csv", ham)
        csv_yaz(cikti / "karsilastirma.csv", ozet)
        csv_yaz(cikti / "eslesmis_farklar.csv", eslesmis)
        print(f"{kimlik}: eşleştirilmiş {len(tohumlar)} tohum tamamlandı", flush=True)
    csv_yaz(cikti / "yakinsama.csv", yakin)
    csv_yaz(cikti / "tanilama.csv", tani)
    boyut_ozeti = []
    for n in dict.fromkeys(s["n"] for s in ozet):
        for ad in ("UB", "NEH", "HDE", "HDE_Y", "SA"):
            satirlar = [s for s in ozet if s["n"] == n and s["yontem"] == ad]
            boyut_ozeti.append({"n": n, "yontem": ad, "ornek_sayisi": len(satirlar),
                "ortalama_sapma_yuzde": float(np.mean([s["ortalama_sapma_yuzde"] for s in satirlar])),
                "ortalama_sure_s": float(np.mean([s["ortalama_sure_s"] for s in satirlar]))})
    csv_yaz(cikti / "boyut_ozeti.csv", boyut_ozeti)
    performans_grafikleri(cikti)
    ayarlar["calisma_durumu"] = "tamamlandi"
    ayarlar["stokastik_kosu_sayisi"] = sum(s["yontem"] in ("HDE", "HDE_Y", "SA") for s in ham)
    (cikti / "ayarlar.json").write_text(json.dumps(ayarlar, ensure_ascii=False, indent=2), encoding="utf-8")
    return boyut_ozeti


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boyutlar", nargs="+", type=int, default=[6, 8, 15, 30, 40])
    parser.add_argument("--ornek", type=int, default=2)
    parser.add_argument("--tekrar", type=int, default=5)
    parser.add_argument("--butce", type=int, default=4000, help="0: SA1000*n adımı +4 UB FE")
    parser.add_argument("--populasyon", type=int, default=30)
    parser.add_argument("--tohum", type=int, default=2026)
    parser.add_argument("--tam-kombinasyon", action="store_true", help="3x3 dağılımın tümünü kullan")
    parser.add_argument("--makale", action="store_true", help="1080 yeni örnek, SA1000*n, HDE aynı FE")
    parser.add_argument("--performans-incele", action="store_true", help="Kayıtlı örnek/tohum/FE ile HDE ve HDE_Y'yi eşleştir")
    parser.add_argument("--kaynak", type=Path, help="Performans karşılaştırması için eski sonuç klasörü")
    parser.add_argument("--cikti", type=Path)
    args = parser.parse_args()
    if args.makale:
        args.boyutlar, args.ornek, args.tekrar = [15, 20, 25, 30, 35, 40], 20, 1
        args.butce, args.tam_kombinasyon = 0, True
    if args.performans_incele:
        performans_incelemesi(args.kaynak, args.cikti)
    else:
        deneyleri_calistir(args.boyutlar, args.ornek, args.tekrar, args.butce,
                           args.populasyon, args.tohum, args.tam_kombinasyon, args.cikti)
