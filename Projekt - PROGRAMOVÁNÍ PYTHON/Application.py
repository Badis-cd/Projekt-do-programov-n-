import csv
import os
import traceback
from functools import reduce
from collections import defaultdict

class Income:
    def __init__(self, datum, kategorie, castka):
        self.datum = datum
        self.kategorie = kategorie
        self.castka = castka

    def get_month(self):
        return self.datum[:7]

class Expense:
    def __init__(self, datum, kategorie, castka):
        self.datum = datum
        self.kategorie = kategorie
        self.castka = castka

    def get_month(self):
        return self.datum[:7]

def update_zustatek(dosavadni_soucet, transakce):
    if isinstance(transakce, Income):
        return dosavadni_soucet + transakce.castka
    else:
        return dosavadni_soucet - transakce.castka

class BudgetSimulator:
    def __init__(self):
        self.transakce = []

    def pridej_transakci(self, nova_transakce):
        self.transakce.append(nova_transakce)

    def generuj_statistiky(self):
        seznam_prijmu = [t.castka for t in self.transakce if isinstance(t, Income)]
        seznam_vydaju = [t.castka for t in self.transakce if isinstance(t, Expense)]

        sum_prijmy = sum(seznam_prijmu)
        sum_vydaje = sum(seznam_vydaju)
        max_prijem = max(seznam_prijmu, default=0)
        max_vydaj = max(seznam_vydaju, default=0)
        celkova_bilance = reduce(update_zustatek, self.transakce, 0)

        return sum_prijmy, sum_vydaje, max_prijem, max_vydaj, celkova_bilance

    def simuluj_po_mesicich(self):
        mesice = defaultdict(list)
        for t in self.transakce:
            mesice[t.get_month()].append(t)
        
        vysledky = []
        kumulativni_zustatek = 0
        for mesic in sorted(mesice.keys()):
            transakce_v_mesici = mesice[mesic]

            mesicni_saldo = reduce(update_zustatek, transakce_v_mesici, 0)
            kumulativni_zustatek += mesicni_saldo
            vysledky.append({
                "mesic": mesic,
                "saldo": mesicni_saldo,
                "stav": kumulativni_zustatek
            })
        return vysledky

class BudgetSystem:
    def __init__(self):
        self.simulator = BudgetSimulator()

    def nacti_soubor(self, nazev_souboru):
        adresar_skriptu = os.path.dirname(os.path.abspath(__file__))
        cesta_k_souboru = os.path.join(adresar_skriptu, nazev_souboru)

        try:
            with open(cesta_k_souboru, encoding='utf-8-sig', newline='') as f:
                reader = csv.reader(f, delimiter=',')
                next(reader, None) 
                
                pocet = 0
                for i, radek in enumerate(reader, start=2):
                    if not radek: continue
                    try:
                        datum, typ, kategorie, castka = radek[0], radek[1], radek[2], float(radek[3])
                        
                        if typ.strip() == "prijem":
                            self.simulator.pridej_transakci(Income(datum, kategorie, castka))
                        elif typ.strip() == "vydaj":
                            self.simulator.pridej_transakci(Expense(datum, kategorie, castka))
                        pocet += 1
                    except (IndexError, ValueError):
                        print(f"Chyba na řádku {i}, přeskakuji.")
            print(f"Úspěšně načteno {pocet} transakcí.")
        except FileNotFoundError:
            print(f"CHYBA: Soubor '{nazev_souboru}' nenalezen.")

    def zobraz_vysledek(self):
        prijmy, vydaje, max_p, max_v, celkem = self.simulator.generuj_statistiky()
        mesicni_data = self.simulator.simuluj_po_mesicich()

 
        print(f"\n{'='*55}")
        print(f"| {'Rok & Měsíc':<10} | {'Měsíční saldo':<15} | {'Koncový stav':<15} |")
        print(f"{'='*55}")
        for r in mesicni_data:
            print(f"| {r['mesic']:<10} | {r['saldo']:>12.2f} Kč | {r['stav']:>12.2f} Kč |")
        

        print(f"\n{'='*40}")
        print(f" CELKOVÝ FINANČNÍ REPORT")
        print(f"{'='*40}")
        print(f" Celkové příjmy:  + {prijmy:.2f} Kč")
        print(f" Celkové výdaje:  - {vydaje:.2f} Kč")
        print(f"{'-'*40}")
        print(f" KONEČNÝ ZŮSTATEK:  {celkem:.2f} Kč")
        print(f"{'='*40}")
        print(f" Nejvyšší příjem:   {max_p:.2f} Kč")
        print(f" Nejvyšší výdaj:    {max_v:.2f} Kč")
        print(f"{'='*40}\n")

if __name__ == "__main__":
    app = BudgetSystem()
    app.nacti_soubor("transakce.csv")
    app.zobraz_vysledek()