import os
import urllib.request
import urllib.parse
import json

M3U_FILE = "lista.m3u"
TG_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TG_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

def wyslij_telegram(wiadomosc):
    if not TG_TOKEN or not TG_CHAT_ID:
        print("Brak danych Telegrama. Raport:\n", wiadomosc)
        return
    url = f"https://telegram.org{TG_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": TG_CHAT_ID,
        "text": wiadomosc,
        "parse_mode": "HTML"
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    urllib.request.urlopen(req)

def sprawdz_i_wyczysc():
    with open(M3U_FILE, "r", encoding="utf-8") as f:
        linie = [l.strip() for l in f if l.strip()]

    nowe_linie = ["#EXTM3U"]
    niedzialajace = []
    ostatni_naglowek = None

    for linia in linie:
        if linia == "#EXTM3U":
            continue
        elif linia.startswith("#EXTINF"):
            ostatni_naglowek = linia
        elif linia.startswith("http"):
            nazwa = ostatni_naglowek.split(",")[-1] if ostatni_naglowek else "Nieznany kanał"
            try:
                req = urllib.request.Request(linia, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    if resp.status == 200:
                        if ostatni_naglowek:
                            nowe_linie.append(ostatni_naglowek)
                        nowe_linie.append(linia)
                    else:
                        niedzialajace.append(f"❌ <b>{nazwa}</b> (Kod: {resp.status})")
            except Exception:
                niedzialajace.append(f"❌ <b>{nazwa}</b> (Błąd połączenia / wygasł)")
            ostatni_naglowek = None

    # Nadpisanie pliku czystą listą
    with open(M3U_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(nowe_linie) + "\n")

    if niedzialajace:
        raport = "🧹 <b>Lista IPTV została wyczyszczona!</b>\nUsunięto niedziałające kanały:\n\n" + "\n".join(niedzialajace)
        wyslij_telegram(raport)
    else:
        print("Wszystkie linki są aktywne. Lista bez zmian.")

if __name__ == "__main__":
    sprawdz_i_wyczysc()
