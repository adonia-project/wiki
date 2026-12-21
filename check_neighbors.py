import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\Carl\Documents")
from wiki_auth import login, get_wikitext

s, csrf = login()

neighbors = ["Sarta", "Varkana", "Volisania", "Monsora", "Rufusia", "Pavia",
             "Rutuli", "Faencia", "Kastruneto", "Svaneti", "Tortona", "Meleto",
             "Aetolia", "Jacan", "Breisland", "Nabia", "Okaiken", "Mercia"]
echia_gaps = ["Camorra", "Cartena", "Salona", "Tufo", "Capua", "Serino",
              "167 BLOCC", "SETTE 700", "Second Republic of Echia", "Echian Drill",
              "Operazione Pulizia", "Adonian Depression", "Roberto Cattaneo",
              "Massimo Della Valle", "Alleanza dell'Interno", "Strage di Salona",
              "First Separation of Echia", "Echian Empire", "Il Patto Nazionale",
              "History of Echia (1537-1638)", "History of Echia (1638-1721)",
              "History of Echia (1721-1774)", "History of Echia (1774-1856)"]

print("=== Neighbor countries ===")
for t in neighbors:
    text = get_wikitext(s, t)
    if text:
        print("  {:20s} EXISTS ({} chars)".format(t, len(text)))
    else:
        print("  {:20s} missing".format(t))

print("\n=== Echia gap articles ===")
for t in echia_gaps:
    text = get_wikitext(s, t)
    if text:
        print("  {:30s} EXISTS ({} chars)".format(t, len(text)))
    else:
        print("  {:30s} missing".format(t))
