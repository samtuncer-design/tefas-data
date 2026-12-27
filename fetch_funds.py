import json
from datetime import datetime, timedelta
from tefas import Crawler

# Takip etmek istediğiniz fon kodlarını buraya ekleyin
FON_KODLARI = ["YAC", "KZL", "TCD", "AFT"]

crawler = Crawler()
bugun = datetime.today()
# Hafta sonu/tatil günlerine denk gelmemek için son 7 günü tara
baslangic = (bugun - timedelta(days=7)).strftime("%Y-%m-%d")
bitis = bugun.strftime("%Y-%m-%d")

sonuclar = {}

for kod in FON_KODLARI:
    try:
        df = crawler.fetch(start=baslangic, end=bitis, name=kod, columns=["code", "date", "price", "title"])
        if not df.empty:
            # En güncel tarihli satırı al
            df = df.sort_values(by="date", ascending=False)
            son_kayit = df.iloc[0]
            sonuclar[kod] = {
                "title": son_kayit["title"],
                "date": str(son_kayit["date"]),
                "price": float(son_kayit["price"])
            }
    except Exception as e:
        print(f"{kod} hatası: {e}")

cikti = {
    "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "funds": sonuclar
}

with open("funds.json", "w", encoding="utf-8") as f:
    json.dump(cikti, f, ensure_ascii=False, indent=2)
