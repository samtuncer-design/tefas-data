import json
import os
import random
import time
from datetime import datetime, timedelta
from tefas import Crawler

# Portföyünüzdeki TEFAS fon kodları
FON_KODLARI = ["TI3", "ALE", "KZL", "YAS", "SAS"]

# Kendi ilk fon alım tarihinizi buraya girin (YYYY-AA-GG)
BASLANGIC_TARIHI = "2025-01-01"
DOSYA_ADI = "funds.json"

crawler = Crawler()
bugun = datetime.today()

# Mevcut JSON varsa yükle, yoksa sıfırdan oluştur
if os.path.exists(DOSYA_ADI):
    with open(DOSYA_ADI, "r", encoding="utf-8") as f:
        veri = json.load(f)
    mevcut_fonlar = veri.get("funds", {})
    # Artımlı güncelleme: Sadece son 7 günü tara
    tarama_baslangic = bugun - timedelta(days=7)
    print("Mevcut veri bulundu. Son 7 gün güncelleniyor...")
else:
    mevcut_fonlar = {}
    tarama_baslangic = datetime.strptime(BASLANGIC_TARIHI, "%Y-%m-%d")
    print(f"İlk kurulum: {BASLANGIC_TARIHI} tarihinden bugüne tüm veriler çekiliyor...")

def parca_cek(kod, s_start, s_end, deneme=2):
    for i in range(deneme):
        try:
            df = crawler.fetch(
                start=s_start,
                end=s_end,
                name=kod,
                columns=["code", "date", "price", "title"]
            )
            return df
        except Exception as e:
            print(f"{kod} ({s_start} - {s_end}) deneme {i+1} hatası: {e}")
            if i < deneme - 1:
                time.sleep(5)  # Hata olursa 5 saniye bekleyip tekrar dene
    return None

for kod in FON_KODLARI:
    if kod not in mevcut_fonlar:
        mevcut_fonlar[kod] = {
            "title": "",
            "history": {}
        }
    
    parca_baslangic = tarama_baslangic
    while parca_baslangic < bugun:
        parca_bitis = min(parca_baslangic + timedelta(days=90), bugun)
        s_start = parca_baslangic.strftime("%Y-%m-%d")
        s_end = parca_bitis.strftime("%Y-%m-%d")
        
        df = parca_cek(kod, s_start, s_end)
        if df is not None and not df.empty:
            df = df.sort_values(by="date", ascending=True)
            mevcut_fonlar[kod]["title"] = str(df.iloc[-1]["title"])
            for _, row in df.iterrows():
                tarih_str = str(row["date"])[:10]
                mevcut_fonlar[kod]["history"][tarih_str] = float(row["price"])
        
        parca_baslangic = parca_bitis + timedelta(days=1)
        
        # TEFAS rate-limit engeline takılmamak için rastgele bekleme
        time.sleep(random.uniform(1.5, 3.5))

    # Tarihleri kronolojik sırala
    mevcut_fonlar[kod]["history"] = dict(sorted(mevcut_fonlar[kod]["history"].items()))

cikti = {
    "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "funds": mevcut_fonlar
}

with open(DOSYA_ADI, "w", encoding="utf-8") as f:
    json.dump(cikti, f, ensure_ascii=False, indent=2)

print("funds.json başarıyla güncellendi.")
