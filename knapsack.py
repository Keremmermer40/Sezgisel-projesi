"""KP01 için HDE: DOI 10.1016/j.jksuci.2024.102093, Bölüm 4.2 ve 5.

Makaledeki belirsizlikler ve açık uygulama kararları README'de açıklanır.
Nesne/class kullanılmaz; sonuçlar sözlük olarak döndürülür.
"""

import math
from time import perf_counter

import numpy as np


def repair_operator_2(cozum, karlar, agirliklar, kapasite, siralama=None):
    """Algoritma 7: düşük p/w oranını DROP, yüksek oranı ADD.

    KP01 yanında makaledeki iki kısıtlı örneğin kontrolü için MKP matrisi
    de kabul edilir. Girdi değiştirilmez. Eşit oranlarda iş indeksi korunur.
    """
    karlar = np.asarray(karlar, dtype=float)
    agirliklar = np.atleast_2d(np.asarray(agirliklar, dtype=float))
    kapasiteler = np.atleast_1d(np.asarray(kapasite, dtype=float))
    cozum = np.asarray(cozum)
    if (karlar.ndim != 1 or karlar.size == 0 or cozum.shape != karlar.shape
            or agirliklar.ndim != 2 or agirliklar.shape[1] != karlar.size
            or kapasiteler.shape != (agirliklar.shape[0],)
            or not np.all(np.isfinite(karlar)) or np.any(karlar < 0)
            or not np.all(np.isfinite(agirliklar)) or np.any(agirliklar <= 0)
            or not np.all(np.isfinite(kapasiteler)) or np.any(kapasiteler < 0)
            or not np.all((cozum == 0) | (cozum == 1))):
        raise ValueError("RO2 için uyumlu boyutlar, ikili çözüm, kâr>=0, ağırlık>0 ve kapasite>=0 gerekir.")
    cozum = cozum.astype(np.int8, copy=True)
    if siralama is None:
        siralama = np.argsort(-karlar / agirliklar, axis=1, kind="stable")
    yukler = agirliklar @ cozum
    if len(kapasiteler) == 1:
        # Aynı DROP/ADD işlemini KP01 için NumPy ile daha hızlı uygula.
        sira = siralama[0]
        if yukler[0] > kapasiteler[0]:
            secili = sira[::-1][cozum[sira[::-1]] == 1]
            azalma = np.cumsum(agirliklar[0, secili])
            adet = int(np.searchsorted(azalma, yukler[0] - kapasiteler[0])) + 1
            cozum[secili[:adet]] = 0
            # Büyük/küçük ağırlıkların birlikte toplanmasında basamak kaybı
            # olabilir. Kalan yükü yeniden ölç; kapasite hâlâ aşılmışsa DROP sürer.
            for esya in secili[adet:]:
                if agirliklar[0] @ cozum <= kapasiteler[0]:
                    break
                cozum[esya] = 0
        kalan = float(kapasiteler[0] - agirliklar[0] @ cozum)
        # Başlangıç boşluğuna sığmayan eşya, boşluk azaldıkça da sığamaz.
        adaylar = sira[(cozum[sira] == 0) & (agirliklar[0, sira] <= kalan)]
        for esya in adaylar:
            if agirliklar[0, esya] <= kalan:
                cozum[esya] = 1
                yeni_yuk = float(agirliklar[0] @ cozum)
                if yeni_yuk <= kapasiteler[0]:
                    kalan = float(kapasiteler[0] - yeni_yuk)
                else:
                    cozum[esya] = 0
        if agirliklar[0] @ cozum > kapasiteler[0]:
            raise ArithmeticError("RO2 sonrası kapasite sağlanamadı.")
        return cozum
    # DROP: her ihlal edilen kısıt için ters oran sırasından çıkar.
    for kisit in range(len(kapasiteler)):
        if yukler[kisit] > kapasiteler[kisit]:
            for esya in siralama[kisit, ::-1]:
                if cozum[esya]:
                    cozum[esya] = 0
                    yukler = agirliklar @ cozum
                    if yukler[kisit] <= kapasiteler[kisit]:
                        break
    # ADD'de en dar kısıt yalnızca bir defa seçilir (Algoritma 7, satır 18).
    kisit = int(np.argmin(kapasiteler - yukler))
    for esya in siralama[kisit]:
        if not cozum[esya]:
            cozum[esya] = 1
            yeni_yukler = agirliklar @ cozum
            if np.all(yeni_yukler <= kapasiteler):
                yukler = yeni_yukler
            else:
                cozum[esya] = 0
    if np.any(agirliklar @ cozum > kapasiteler):
        raise ArithmeticError("RO2 sonrası kapasiteler sağlanamadı.")
    return cozum


def transfer_ile_ikili(vektor, uretec, transfer="random"):
    """Tablo 1 ve Denklem 38; V ailesi de Bernoulli eşlemesi kullanır.

    'random': aday başına sekiz fonksiyondan birini eşit olasılıkla seçme,
    makaledeki seçme sıklığı eksikliğini tamamlayan açık proje kararıdır.
    """
    adlar = ("S1", "S2", "S3", "S4", "V1", "V2", "V3", "V4")
    if transfer == "random":
        transfer = adlar[int(uretec.integers(8))]
    if transfer not in adlar:
        raise ValueError("Transfer random, S1-S4 veya V1-V4 olmalıdır.")
    vektor = np.asarray(vektor, dtype=float)
    if vektor.ndim != 1 or not np.all(np.isfinite(vektor)):
        raise ValueError("Transfer girdisi sonlu, tek boyutlu bir vektör olmalıdır.")
    if transfer.startswith("S"):
        carpan = {"S1": 1.0, "S2": 2.0, "S3": 0.5, "S4": 1 / 3}[transfer]
        # Kararlı sigmoid: taşmaya yol açan exp(+çok büyük) hesaplanmaz.
        us = np.exp(-np.abs(carpan * vektor))
        olasilik = np.where(vektor >= 0, 1 / (1 + us), us / (1 + us))
    elif transfer == "V1":
        olasilik = np.abs(2 / np.pi * np.arctan(np.pi * vektor / 2))
    elif transfer == "V2":
        olasilik = np.abs(np.tanh(vektor))
    elif transfer == "V3":
        # Tablo 1'de pay 'a' basılmış ve tanımlanmamıştır. Burada x yorumu
        # seçilmiştir; bu belirsizlik yüzünden birebir yazar kodu iddia edilmez.
        olasilik = np.abs(vektor / np.hypot(1, vektor))
    else:
        olasilik = np.array([abs(math.erf(np.sqrt(np.pi) * x / 2)) for x in vektor])
    return (olasilik >= uretec.random(vektor.size)).astype(np.int8)


def mutasyon_ve_caprazlama(populasyon, degerler, hedef, uretec, cr=0.3,
                           olcekleme="denklem", maksimize=True):
    """Denklem 13-16: hedef taban + iki fark; ardından binom çaprazlama.

    Bu ortak DE adımı scheduling.py tarafından da kullanılır. Algoritma 8,
    satır 16/21 uyarınca saklanan genotip süreklidir; ikili fenotip ayrıdır.
    """
    adaylar = np.delete(np.arange(len(populasyon)), hedef)
    a, b, c, d = uretec.choice(adaylar, 4, replace=False)
    if olcekleme == "tablo":
        # Tablo 3'teki F=0.5, Denklem 14-15 ile çelişir; duyarlılık seçeneği.
        f1 = f2 = 0.5
    elif olcekleme == "denklem":
        r1, r2 = uretec.choice(adaylar, 2, replace=False)
        en_kotu = np.min(degerler) if maksimize else np.max(degerler)
        payda1 = en_kotu - degerler[r1]
        payda2 = en_kotu - degerler[r2]
        # Makalede 0 payda tanımlı değil. O farkı etkisiz bırakmak proje kararı.
        f1 = (degerler[hedef] - degerler[r1]) / payda1 if payda1 != 0 else 0.0
        f2 = (degerler[hedef] - degerler[r2]) / payda2 if payda2 != 0 else 0.0
    else:
        raise ValueError("olcekleme 'denklem' veya 'tablo' olmalıdır.")
    mutant = (populasyon[hedef] + f1 * (populasyon[a] - populasyon[b])
              + f2 * (populasyon[c] - populasyon[d]))
    maske = uretec.random(populasyon.shape[1]) <= cr
    maske[uretec.integers(populasyon.shape[1])] = True
    return np.where(maske, mutant, populasyon[hedef])


def hde(karlar, agirliklar, kapasite, populasyon_boyutu=30,
        maksimum_degerlendirme=50000, cr=0.3, tohum=42,
        transfer="random", olcekleme="denklem"):
    """HDE çalıştır; çözüm, kâr, süre, gerçek FE sayısı ve yakınsama döndür.

    Başlangıç: Denklem 36'daki sürekli x ve Denklem 37'deki ikili x_b.
    Her yeni aday önce ham, sonra RO2 sonrası değerlendirilir (Şekil 2).
    Uygunsuz ham adayın puanı 0'dır; kârlar negatif olamaz. Başlangıçta
    RO2 çağrılmaz: Algoritma 8'in ilk iki satırına ek adım konulmaz.
    """
    baslangic = perf_counter()
    karlar = np.asarray(karlar, dtype=float)
    agirliklar = np.asarray(agirliklar, dtype=float)
    if (karlar.ndim != 1 or agirliklar.shape != karlar.shape or karlar.size == 0
            or not np.all(np.isfinite(karlar)) or not np.all(np.isfinite(agirliklar))
            or np.any(karlar < 0) or np.any(agirliklar <= 0)
            or np.ndim(kapasite) != 0 or not np.isfinite(kapasite) or kapasite < 0):
        raise ValueError("Kârlar sonlu ve >=0, ağırlıklar >0, kapasite >=0 olmalıdır.")
    if (isinstance(populasyon_boyutu, (bool, np.bool_))
            or not isinstance(populasyon_boyutu, (int, np.integer)) or populasyon_boyutu < 5
            or isinstance(maksimum_degerlendirme, (bool, np.bool_))
            or not isinstance(maksimum_degerlendirme, (int, np.integer))
            or maksimum_degerlendirme < populasyon_boyutu + 2 or not 0 <= cr <= 1):
        raise ValueError("N>=5, FE>=N+2 ve 0<=Cr<=1 gereklidir.")
    if transfer not in ("random", "S1", "S2", "S3", "S4", "V1", "V2", "V3", "V4"):
        raise ValueError("Geçersiz transfer fonksiyonu.")
    if olcekleme not in ("denklem", "tablo"):
        raise ValueError("Geçersiz ölçekleme.")
    uretec = np.random.default_rng(tohum)
    populasyon = uretec.random((populasyon_boyutu, karlar.size))
    ikili_cozumler = (populasyon > 0.5).astype(np.int8)
    degerler = ikili_cozumler @ karlar
    if not np.all(np.isfinite(degerler)):
        raise FloatingPointError("Başlangıç kârları taştı; sonlu olmayan sonuç kabul edilmedi.")
    degerler[ikili_cozumler @ agirliklar > kapasite] = 0
    en_iyi = np.zeros(karlar.size, dtype=np.int8)
    en_iyi_deger = 0.0
    gecmis = []
    for cozum, deger in zip(ikili_cozumler, degerler):
        if deger > en_iyi_deger:
            en_iyi, en_iyi_deger = cozum.copy(), float(deger)
        gecmis.append(en_iyi_deger)
    siralama = np.argsort(-karlar / agirliklar, kind="stable")[None, :]
    sayac = populasyon_boyutu
    while sayac < maksimum_degerlendirme:
        # Algoritma 8 gibi sırayla kabul: güncellenen popülasyon kullanılır.
        for hedef in range(populasyon_boyutu):
            if sayac >= maksimum_degerlendirme:
                break
            deneme = mutasyon_ve_caprazlama(
                populasyon, degerler, hedef, uretec, cr, olcekleme)
            if not np.all(np.isfinite(deneme)):
                raise FloatingPointError("Sürekli genotip taştı; koşu gizlice kırpılmadı.")
            ikili = transfer_ile_ikili(deneme, uretec, transfer)
            deger = float(ikili @ karlar) if ikili @ agirliklar <= kapasite else 0.0
            if not np.isfinite(deger):
                raise FloatingPointError("Aday kârı taştı; sonlu olmayan sonuç kabul edilmedi.")
            sayac += 1
            if deger > degerler[hedef]:
                populasyon[hedef], degerler[hedef] = deneme, deger
            if deger > en_iyi_deger:
                en_iyi, en_iyi_deger = ikili.copy(), deger
            gecmis.append(en_iyi_deger)
            if sayac >= maksimum_degerlendirme:
                break
            ikili = repair_operator_2(ikili, karlar, agirliklar, kapasite, siralama)
            deger = float(ikili @ karlar)
            if ikili @ agirliklar > kapasite or not np.isfinite(deger):
                raise ArithmeticError("Onarılmış aday kapasiteyi veya sonlu kâr koşulunu sağlamıyor.")
            sayac += 1
            if deger > degerler[hedef]:
                populasyon[hedef], degerler[hedef] = deneme, deger
            if deger > en_iyi_deger:
                en_iyi, en_iyi_deger = ikili.copy(), deger
            gecmis.append(en_iyi_deger)
    return {"cozum": en_iyi, "deger": en_iyi_deger,
            "agirlik": float(en_iyi @ agirliklar), "sure": perf_counter() - baslangic,
            "degerlendirme": sayac, "yakinsama": np.asarray(gecmis)}


if __name__ == "__main__":
    sonuc = hde([6, 10, 12, 7, 3], [2, 4, 6, 3, 1], 10,
                maksimum_degerlendirme=1000, tohum=42)
    print("Seçim:", sonuc["cozum"].tolist())
    print(f"Kâr: {sonuc['deger']:g}, ağırlık: {sonuc['agirlik']:g}/10")
