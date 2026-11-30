"""HDE'nin tek makine çizelgelemeye açıkça belirtilmiş proje uyarlaması.

Model ve UB/NEH/SA: DOI 10.3390/math12040610, Bölüm 2-4.
Sürekli DE adımı: ilk makalenin Denklem 13-16'sı, knapsack.py'den alınır.
Rastgele anahtarlar ve ekleme komşuluğu bu projenin uyarlamasıdır.
"""

import argparse
from itertools import permutations
from time import perf_counter

import numpy as np

from knapsack import mutasyon_ve_caprazlama


def _verileri_hazirla(b, r, w, t0):
    """Bütün yöntemlerin aynı problem tanımını kullanmasını sağlar."""
    b, r, w = (np.asarray(dizi, dtype=float) for dizi in (b, r, w))
    if (b.ndim != 1 or b.size == 0 or r.shape != b.shape or w.shape != b.shape
            or not all(np.all(np.isfinite(dizi)) for dizi in (b, r, w))
            or np.any(b < 0) or np.any(r < 0) or np.any(w <= 0)
            or np.ndim(t0) != 0 or not np.isfinite(t0) or t0 <= 0):
        raise ValueError("Eşit uzunlukta sonlu b>=0, r>=0, w>0 ve t0>0 gereklidir.")
    return b, r, w, float(t0)


def _twct(sira, b, r, w, t0):
    """Doğrulanmış girdilerde Denklem 1-5'in doğrudan hesaplanması."""
    zaman, toplam = t0, 0.0
    for is_no in sira:
        baslama = max(zaman, r[is_no])
        # p_j=b_j*S_j; makalede a_j sabit işlem süresi terimi bulunmaz.
        zaman = baslama * (1.0 + b[is_no])
        toplam += w[is_no] * zaman
    if not np.isfinite(toplam):
        raise FloatingPointError("Çizelgenin tamamlanma süreleri sayısal olarak taştı.")
    return float(toplam)


def schedule_degerlendir(sira, b, r, w, t0=1, kismi=False):
    """Sıranın TWCT değerini döndürür; her iş yalnızca bir kez bulunmalıdır.

    kismi=True yalnızca NEH'in eksik işli ara sıralarını değerlendirmek içindir.
    Sabit bir sıra için erken başlatma yeterlidir: beklemek, b>=0 ve w>0
    olduğundan hiçbir tamamlanma zamanını iyileştirmez.
    """
    b, r, w, t0 = _verileri_hazirla(b, r, w, t0)
    sira = np.asarray(sira)
    if (sira.ndim != 1 or (sira.size and sira.dtype.kind not in "iu")
            or np.any(sira < 0) or np.any(sira >= len(b))
            or len(np.unique(sira)) != len(sira)
            or (not kismi and len(sira) != len(b))):
        raise ValueError("Sıra, 0..n-1 iş indekslerinin tekrarsız permütasyonu olmalıdır.")
    return _twct(sira.astype(int), b, r, w, t0)


def ub(b, r, w, t0=1):
    """İkinci makale Algoritma 1: dört sıralama kuralının en iyisi."""
    baslangic = perf_counter()
    b, r, w, t0 = _verileri_hazirla(b, r, w, t0)
    kurallar = (r, b, b / (w * (1 + b)), -w)
    en_iyi_sira, en_iyi = None, float("inf")
    gecmis = []
    for kural in kurallar:
        # Eşitliklerde iş indeksi korunması açık bir uygulama tercihidir.
        sira = np.argsort(kural, kind="stable")
        deger = _twct(sira, b, r, w, t0)
        if deger < en_iyi:
            en_iyi_sira, en_iyi = sira.copy(), deger
        gecmis.append(en_iyi)
    return {"cozum": en_iyi_sira, "deger": en_iyi,
            "sure": perf_counter() - baslangic, "degerlendirme": 4,
            "yakinsama": np.asarray(gecmis)}


def neh(b, r, w, t0=1):
    """Algoritma 4: UB sırasını kullanarak kısmi sıralara en iyi ekleme."""
    baslangic = perf_counter()
    b, r, w, t0 = _verileri_hazirla(b, r, w, t0)
    ilk = ub(b, r, w, t0)
    is_listesi = ilk["cozum"]
    sayac = ilk["degerlendirme"]
    if len(b) == 1:
        ilk["sure"] = perf_counter() - baslangic
        return ilk
    sira = []
    for adet in range(2, len(b) + 1):
        if adet == 2:
            adaylar = [is_listesi[:2].tolist(), is_listesi[:2][::-1].tolist()]
        else:
            yeni_is = int(is_listesi[adet - 1])
            adaylar = [sira[:konum] + [yeni_is] + sira[konum:]
                       for konum in range(adet)]
        degerler = [_twct(aday, b, r, w, t0) for aday in adaylar]
        sayac += len(adaylar)
        sira = adaylar[int(np.argmin(degerler))]
    deger = min(degerler)
    # Kısmi amaç değerleri, farklı sayıda iş içerdikleri için tam çözüm
    # yakınsaması değildir. Eksik noktaları NaN bırak; son n tam adayın
    # o ana kadarki en iyisini yaz. Nihai sonucu geçmişe kopyalama.
    gecmis = (ilk["yakinsama"].tolist() + [np.nan] * (sayac - 4 - len(b))
              + np.minimum.accumulate(degerler).tolist())
    return {"cozum": np.asarray(sira, dtype=int), "deger": deger,
            "sure": perf_counter() - baslangic, "degerlendirme": sayac,
            "yakinsama": np.asarray(gecmis)}


def sa(b, r, w, t0=1, tohum=42, iterasyon=None,
       maksimum_degerlendirme=None):
    """Algoritma 5: UB başlangıcı, PI, exp(-k*Delta G), eta=1.

    Makale varsayılanı 1000*n iterasyondur. FE bütçesi verilirse dört UB
    değerlendirmesi de bütçeye dahildir; bütçede durmak proje deney ayarıdır.
    """
    baslangic = perf_counter()
    b, r, w, t0 = _verileri_hazirla(b, r, w, t0)
    if iterasyon is None:
        iterasyon = 1000 * len(b)
    if (isinstance(iterasyon, (bool, np.bool_))
            or not isinstance(iterasyon, (int, np.integer)) or iterasyon < 0):
        raise ValueError("İterasyon sayısı negatif olmayan tam sayı olmalıdır.")
    if maksimum_degerlendirme is not None:
        if (isinstance(maksimum_degerlendirme, (bool, np.bool_))
                or not isinstance(maksimum_degerlendirme, (int, np.integer))
                or maksimum_degerlendirme < 4):
            raise ValueError("FE bütçesi en az dört olmalıdır (UB maliyeti).")
        iterasyon = min(iterasyon, maksimum_degerlendirme - 4)
    sonuc = ub(b, r, w, t0)
    mevcut_sira, mevcut_deger = sonuc["cozum"].copy(), sonuc["deger"]
    en_iyi_sira, en_iyi = mevcut_sira.copy(), mevcut_deger
    gecmis = sonuc["yakinsama"].tolist()
    uretec = np.random.default_rng(tohum)
    for k in range(1, iterasyon + 1 if len(b) > 1 else 1):
        a, c = uretec.choice(len(b), 2, replace=False)
        aday = mevcut_sira.copy()
        aday[a], aday[c] = aday[c], aday[a]
        deger = _twct(aday, b, r, w, t0)
        fark = deger - mevcut_deger
        # Delta G normalize edilmez; makaledeki eta=1 aynen kullanılır.
        if fark <= 0 or uretec.random() < np.exp(-k * fark):
            mevcut_sira, mevcut_deger = aday, deger
        if deger < en_iyi:
            en_iyi_sira, en_iyi = aday.copy(), deger
        gecmis.append(en_iyi)
    return {"cozum": en_iyi_sira, "deger": en_iyi,
            "sure": perf_counter() - baslangic, "degerlendirme": len(gecmis),
            "yakinsama": np.asarray(gecmis)}


def hde_scheduling(b, r, w, t0=1, populasyon_boyutu=30,
                   maksimum_degerlendirme=5000, cr=0.3, tohum=42,
                   olcekleme="denklem", iyilestirme=False, tanilama=False):
    """Rastgele anahtar temsiliyle HDE uyarlaması; bu bir proje yöntemidir.

    Korunan: sürekli popülasyon, Denklem 13-16 mutasyon/çaprazlama,
    sırayla elitist seçim ve ham/iyileştirilmiş adayın ayrı değerlendirilmesi.
    Değişen: ikili eşleme yerine kararlı argsort permütasyonu; makaledeki
    RO2 yerine tek rastgele ekleme komşusu; maksimizasyon yerine minimizasyon.
    UB ile bir bireyi başlatmak da projeye aittir; SA ile ortak ön işlemdir.

    iyilestirme=True, ayrı HDE_Y proje varyantıdır: tek rastgele komşu
    yerine mevcut bireyden bir işi çıkarıp bütün ekleme konumlarını dener.
    Her yeni komşu aynı FE bütçesinden harcanır. DE/başlangıç değişmez.
    tanilama=True yalnız ölçüm yapar; rastgele sayı ve ek amaç çağrısı üretmez.
    """
    baslangic = perf_counter()
    b, r, w, t0 = _verileri_hazirla(b, r, w, t0)
    if (isinstance(populasyon_boyutu, (bool, np.bool_))
            or not isinstance(populasyon_boyutu, (int, np.integer)) or populasyon_boyutu < 5
            or isinstance(maksimum_degerlendirme, (bool, np.bool_))
            or not isinstance(maksimum_degerlendirme, (int, np.integer))
            or maksimum_degerlendirme < populasyon_boyutu + 5 or not 0 <= cr <= 1
            or olcekleme not in ("denklem", "tablo")
            or not isinstance(iyilestirme, (bool, np.bool_))
            or not isinstance(tanilama, (bool, np.bool_))):
        raise ValueError("N>=5, FE>=N+5, 0<=Cr<=1 ve geçerli ölçekleme gereklidir.")
    uretec = np.random.default_rng(tohum)
    ilk = ub(b, r, w, t0)
    en_iyi_sira, en_iyi = ilk["cozum"].copy(), ilk["deger"]
    gecmis = ilk["yakinsama"].tolist()
    n = len(b)
    populasyon = uretec.random((populasyon_boyutu, n))
    populasyon[0, en_iyi_sira] = (np.arange(n) + 0.5) / n
    degerler = np.empty(populasyon_boyutu)
    degerler[0] = en_iyi
    for birey in range(1, populasyon_boyutu):
        sira = np.argsort(populasyon[birey], kind="stable")
        degerler[birey] = _twct(sira, b, r, w, t0)
        if degerler[birey] < en_iyi:
            en_iyi_sira, en_iyi = sira.copy(), float(degerler[birey])
        gecmis.append(en_iyi)
    ham_kabul, yerel_kabul, ayni_ham_sira = 0, 0, 0
    ham_aday_sayisi, yerel_aday_sayisi = 0, 0
    tanilama_kaydi = []
    sonraki_olcum = len(gecmis)
    while True:
        if tanilama and (len(gecmis) >= sonraki_olcum
                         or len(gecmis) == maksimum_degerlendirme):
            siralar = np.argsort(populasyon, axis=1, kind="stable")
            farkli_sira = len(np.unique(siralar, axis=0))
            tanilama_kaydi.append({
                "FE": len(gecmis), "en_iyi": en_iyi,
                "farkli_sira_sayisi": farkli_sira,
                "farkli_sira_orani": farkli_sira / populasyon_boyutu,
                "farkli_uygunluk_sayisi": len(np.unique(degerler)),
                "anahtar_araligi": float(np.max(populasyon) - np.min(populasyon)),
                "ham_aday_sayisi": ham_aday_sayisi,
                "yerel_aday_sayisi": yerel_aday_sayisi,
                "ham_kabul": ham_kabul, "yerel_kabul": yerel_kabul,
                "ayni_ham_sira": ayni_ham_sira})
            sonraki_olcum = len(gecmis) + max(1, maksimum_degerlendirme // 10)
        if len(gecmis) >= maksimum_degerlendirme:
            break
        for hedef in range(populasyon_boyutu):
            if len(gecmis) >= maksimum_degerlendirme:
                break
            deneme = mutasyon_ve_caprazlama(
                populasyon, degerler, hedef, uretec, cr, olcekleme,
                maksimize=False)
            if not np.all(np.isfinite(deneme)):
                raise FloatingPointError("Anahtarlar taştı; gizli sınır kırpması uygulanmadı.")
            sira = np.argsort(deneme, kind="stable")
            if tanilama:
                ayni_ham_sira += int(np.array_equal(
                    sira, np.argsort(populasyon[hedef], kind="stable")))
            deger = _twct(sira, b, r, w, t0)
            ham_aday_sayisi += 1
            if deger < degerler[hedef]:
                populasyon[hedef], degerler[hedef] = deneme, deger
                ham_kabul += 1
            if deger < en_iyi:
                en_iyi_sira, en_iyi = sira.copy(), deger
            gecmis.append(en_iyi)
            if len(gecmis) >= maksimum_degerlendirme:
                break
            if iyilestirme:
                # HDE_Y: kötü ham adayın çevresine bütçe harcamak yerine,
                # elitist seçimden sonraki mevcut bireyi yerel olarak iyileştir.
                # Bir rastgele işin bütün yeni konumları denenir; merkez sabittir.
                merkez = np.argsort(populasyon[hedef], kind="stable")
                eski = int(uretec.integers(n))
                kisa_sira = np.delete(merkez, eski)
                en_iyi_komsu, komsu_degeri = merkez, float(degerler[hedef])
                for yeni in range(n):
                    if yeni == eski:
                        continue  # Mevcut sıranın puanı zaten biliniyor.
                    if len(gecmis) >= maksimum_degerlendirme:
                        break
                    komsu = np.insert(kisa_sira, yeni, merkez[eski])
                    deger = _twct(komsu, b, r, w, t0)
                    yerel_aday_sayisi += 1
                    if deger < komsu_degeri:
                        en_iyi_komsu, komsu_degeri = komsu.copy(), deger
                    if deger < en_iyi:
                        en_iyi_sira, en_iyi = komsu.copy(), deger
                    gecmis.append(en_iyi)
                if komsu_degeri < degerler[hedef]:
                    populasyon[hedef, en_iyi_komsu] = (np.arange(n) + 0.5) / n
                    degerler[hedef] = komsu_degeri
                    yerel_kabul += 1
                continue
            # PROJE UYARLAMASI: kapasite onarımı yerine sıradan bir işi
            # çıkarıp başka konuma ekle. Ham aday iyileşmese de komşusu denenir.
            if n > 1:
                eski, yeni = uretec.choice(n, 2, replace=False)
                komsu = np.insert(np.delete(sira, eski), yeni, sira[eski])
            else:
                komsu = sira.copy()
            deger = _twct(komsu, b, r, w, t0)
            yerel_aday_sayisi += 1
            if deger < degerler[hedef]:
                # Kabul edilen genotip, gerçekten puanlanan komşuyu kodlamalıdır.
                populasyon[hedef, komsu] = (np.arange(n) + 0.5) / n
                degerler[hedef] = deger
                yerel_kabul += 1
            if deger < en_iyi:
                en_iyi_sira, en_iyi = komsu.copy(), deger
            gecmis.append(en_iyi)
    sonuc = {"cozum": en_iyi_sira, "deger": en_iyi,
             "sure": perf_counter() - baslangic, "degerlendirme": len(gecmis),
             "yakinsama": np.asarray(gecmis)}
    if tanilama:
        sonuc["tanilama"] = tanilama_kaydi
    return sonuc


def kesin_cozum(b, r, w, t0=1):
    """En fazla dokuz işte bütün n! sırayı tarayan bağımsız kesin kontrol.

    Bu sade tarama makalenin BB algoritması olarak sunulmaz.
    Büyük geçmiş dizisi yerine yalnızca nihai değer ve FE konumu tutulur.
    """
    baslangic = perf_counter()
    b, r, w, t0 = _verileri_hazirla(b, r, w, t0)
    if len(b) > 9:
        raise ValueError("Tam tarama en fazla dokuz iş için kullanılabilir.")
    en_iyi_sira, en_iyi, sayac = None, float("inf"), 0
    for sira in permutations(range(len(b))):
        deger = _twct(sira, b, r, w, t0)
        sayac += 1
        if deger < en_iyi:
            en_iyi_sira, en_iyi = sira, deger
    return {"cozum": np.asarray(en_iyi_sira), "deger": en_iyi,
            "sure": perf_counter() - baslangic, "degerlendirme": sayac,
            "yakinsama": np.asarray([en_iyi]),
            "yakinsama_degerlendirmeleri": np.asarray([sayac])}


def kontrol():
    """El hesabı, bağımsız tarama, kısıtlar ve tekrarlanabilirlik kontrolleri."""
    if not __debug__:
        raise RuntimeError("Doğruluk kontrolleri -O seçeneğiyle çalıştırılamaz.")
    assert np.isclose(schedule_degerlendir([0, 1], [.1, .2], [3, 1], [2, 1]), 10.56)
    assert np.isclose(schedule_degerlendir([1, 0], [.1, .2], [3, 1], [2, 1]), 7.8)
    uretec = np.random.default_rng(2026)
    for n in (1, 2, 5, 6):
        b = uretec.uniform(.05, .15, n)
        r = uretec.integers(1, 51, n)
        w = uretec.integers(1, 11, n)
        kesin = kesin_cozum(b, r, w)
        sonuclar = [ub(b, r, w), neh(b, r, w),
                    sa(b, r, w, maksimum_degerlendirme=100),
                    hde_scheduling(b, r, w, populasyon_boyutu=8,
                                   maksimum_degerlendirme=101),
                    hde_scheduling(b, r, w, populasyon_boyutu=8,
                                   maksimum_degerlendirme=101, iyilestirme=True)]
        assert sonuclar[0]["degerlendirme"] == 4
        assert sonuclar[1]["degerlendirme"] == (4 if n == 1 else 4 + sum(range(2, n + 1)))
        assert sonuclar[-1]["degerlendirme"] == 101
        for sonuc in sonuclar:
            sira = sonuc["cozum"]
            assert sorted(sira.tolist()) == list(range(n))
            assert sonuc["deger"] + 1e-8 >= kesin["deger"]
            assert np.isclose(schedule_degerlendir(sira, b, r, w), sonuc["deger"])
            # Ayrı hesap: hazır olma, çakışmama ve işlem süresi denklemi.
            onceki, toplam = 1.0, 0.0
            for j in sira:
                baslama = max(onceki, float(r[j]))
                bitis = baslama + float(b[j]) * baslama
                assert baslama >= r[j] and baslama >= onceki
                toplam += float(w[j]) * bitis
                onceki = bitis
            assert np.isclose(toplam, sonuc["deger"])
            if sonuc is not sonuclar[1]:
                assert np.all(np.diff(sonuc["yakinsama"]) <= 1e-8)
            assert np.isclose(sonuc["yakinsama"][-1], sonuc["deger"])
        for yontem in (sa, hde_scheduling):
            a = yontem(b, r, w, tohum=17, maksimum_degerlendirme=100)
            c = yontem(b, r, w, tohum=17, maksimum_degerlendirme=100)
            assert np.array_equal(a["cozum"], c["cozum"])
            assert np.array_equal(a["yakinsama"], c["yakinsama"])
        a = hde_scheduling(b, r, w, tohum=17, maksimum_degerlendirme=100,
                           iyilestirme=True, tanilama=True)
        c = hde_scheduling(b, r, w, tohum=17, maksimum_degerlendirme=100,
                           iyilestirme=True)
        assert np.array_equal(a["yakinsama"], c["yakinsama"])
        assert a["tanilama"][-1]["FE"] == a["degerlendirme"] == 100
        esit_r = np.full(n, 7.0)
        rho_sirasi = np.argsort(b / (w * (1 + b)), kind="stable")
        assert np.isclose(schedule_degerlendir(rho_sirasi, b, esit_r, w),
                          kesin_cozum(b, esit_r, w)["deger"])
    for hatali_sira in ([0, 0], [0], [0, 2], [.0, 1.]):
        try:
            schedule_degerlendir(hatali_sira, [.1, .2], [3, 1], [2, 1])
        except ValueError:
            pass
        else:
            raise AssertionError("Geçersiz sıra kabul edildi.")
    print("Scheduling kontrolleri geçti: model, tam tarama, kısıtlar, FE, sabit tohum.")


if __name__ == "__main__":
    ayarlar = argparse.ArgumentParser(description=__doc__)
    ayarlar.add_argument("--kontrol", action="store_true")
    if ayarlar.parse_args().kontrol:
        kontrol()
    else:
        b = [.08, .12, .06, .10, .14]
        r, w = [2, 9, 1, 6, 4], [4, 8, 3, 6, 2]
        for ad, sonuc in (("HDE uyarlama", hde_scheduling(b, r, w)),
                          ("NEH", neh(b, r, w)), ("SA", sa(b, r, w)),
                          ("Kesin", kesin_cozum(b, r, w))):
            print(f"{ad}: sıra={sonuc['cozum'].tolist()}, TWCT={sonuc['deger']:.6f}, "
                  f"FE={sonuc['degerlendirme']}, süre={sonuc['sure']:.4f} s")
