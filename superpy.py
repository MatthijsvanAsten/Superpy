# Imports
import argparse
import csv
from datetime import date, datetime, timedelta
from rich.console import Console
from rich.table import Table
import json 

# Do not change these lines.
__winc_id__ = "a2bc36ea784242e4989deb157d527ba0"
__human_name__ = "superpy"

DATE_FORMAT = "%Y-%m-%d"
console = Console()

def get_today():#datum in orde krijgen, zodat je de timemachine krijgt
    try:
        with open("current_date.txt", "r") as file:
            date_string = file.read().strip()

        if not date_string:  # als bestand leeg is
            raise ValueError("empty date")

        return datetime.strptime(date_string, DATE_FORMAT).date() #dit gaat echt om de de datum, zie .date dus zonder tijd

    except: #mocht er iets niet kloppen met de datum, dan zal die terug gaan naar de echte datum
        
        today = date.today()
        set_today(today)
        return today


def set_today(d): #opslaan van de datum
    with open("current_date.txt", "w") as file:
        file.write(d.strftime(DATE_FORMAT))  # datum opslaan als tekst


def advance_time(days): #mogelijkheid om door de dagen heen te gaan, en de nieuwe datum komt naar voren
    today = get_today()
    new_date = today + timedelta(days=days)
    set_today(new_date)
    return new_date

#nu csv bestanden in orde maken
def read_csv(filename):
    try:
        with open(filename, "r", newline="") as file:
            reader = csv.reader(file)
            return list(reader)
    except FileNotFoundError:
        return []#lege data zodat het verder kan als data later komt
        


def get_next_id(filename): #zorgt voor unieke id's 
    data = read_csv(filename)
    data = [row for row in data if row and not row[0] == "id"] 
    return len(data) + 1

#Hier gaat de voorraad in (buy) en verkocht (sell) en omzet geregeld worden.

def buy_product(product_name, price, expiration_date):
    today = get_today()# gebruik de datum
    file_exists = len(read_csv("bought.csv")) > 0 #Beoordeelt of de header al bestaat

    with open("bought.csv", "a", newline="") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["id", "product_name", "buy_date", "buy_price", "expiration_date"]) #als header niet bestaat toevoegen met deze namen. 
        writer.writerow([ #dit is hetgene dat mee gegeven wordt
            get_next_id("bought.csv"),
            product_name,
            today.strftime(DATE_FORMAT),
            price,
            expiration_date.strftime(DATE_FORMAT)
        ])

def sell_product(product_name, price): #verkoop van product
    today = get_today()
    bought = read_csv("bought.csv")
    sold = read_csv("sold.csv")
    sold_ids = {row[1] for row in sold if row[0] != "id"} #set van verkochte producten

    for row in bought:
        if row[0] == "id": #header bestaat al, dus overslaan
            continue
        bought_id = row[0]
        expiration_date = datetime.strptime(row[4], DATE_FORMAT).date() #hier wordt de data opgehaald , 0 geeft ID aan, 4 geeft vervaldatum aan

        if row[1] == product_name and bought_id not in sold_ids and expiration_date >= today: #dit bepaald of product verkocht mag worden, klopt het product, nog niet verkocht en niet expired?
            days_left = (expiration_date - today).days

            if days_left <= 1: #korting toepassen, net als appie 35% korting, dit is een bepaalde logica en non-trivial feature
                price = round(price * 0.65, 2)
                print(f"Discount applied! New price: €{price}") #dynamische prijs afhankelijk van je product 

            with open("sold.csv", "a", newline="") as file: #registreren van de verkoop
                writer = csv.writer(file)
                if len(read_csv("sold.csv")) == 0:
                    writer.writerow(["id", "bought_id", "product_name", "sell_date", "sell_price"])
                writer.writerow([get_next_id("sold.csv"), bought_id, product_name, today.strftime(DATE_FORMAT), price])
            print(f"{product_name} sold for €{price:.2f}")
            return

    print("ERROR: Product not in stock.")

#Dit deel gaat over voorraad
def report_inventory(): #datum ophalen
    today = get_today()

    bought = read_csv("bought.csv")
    sold = read_csv("sold.csv")

    sold_ids = {row[1] for row in sold}#haalt verkochte producten op 
    inventory = [] #kan de voorraad in komen

    for row in bought:
        if row[0] == "id":
            continue
        bought_id = row[0]
        product_name = row[1]
        buy_price = float(row[3])
        expiration_date = datetime.strptime(row[4], DATE_FORMAT).date() #haalt de gegevens op, met de getallen reflecteert welke gegevens

        if bought_id in sold_ids: #al verkocht? overslaan
            continue

        if expiration_date < today: #over de datum? Overslaan
            continue

        inventory.append([product_name, buy_price, expiration_date]) #wel gekocht, maar nog niet verkocht en niet over de datum toevoegen aan inventory

    if not inventory:
        print("Inventory is empty")
        return

    table = Table(title="Inventory") #dit zorgt voor goede opmaak van de table
    table.add_column("Product")
    table.add_column("Price")
    table.add_column("Expiry")

    for item in inventory: #geeft de juiste waardes mee inde table
        table.add_row(
            item[0],
            f"€{item[1]:.2f}",
            item[2].strftime(DATE_FORMAT)
        )

    console.print(table) #toont de tabel


def export_near_expiry_discount(): #extra featuree | Json file | Klanten krijgen 35% korting op bijna verlopen korting, net als bij de appie, maar dit geeft inzichten voor de verkoop
    today = get_today()

    bought = read_csv("bought.csv")
    sold = read_csv("sold.csv")

    sold_ids = {row[1] for row in sold}
    discount_items = []

    for row in bought:
        if row[0] == "id":
            continue
        bought_id = row[0]
        product_name = row[1]
        buy_price = float(row[3])
        expiration_date = datetime.strptime(row[4], DATE_FORMAT).date()
        if bought_id in sold_ids:
            continue

        days_left = (expiration_date - today).days

        if 0 <= days_left <= 1:
            discount_items.append({
                "product": product_name,
                "original": buy_price,
                "discount": round(buy_price * 0.65, 2)
            })

    with open("discount_report.json", "w") as f:
        json.dump(discount_items, f, indent=4) #indent = 4 zorgt voor mooi inspringen


#omzet
def report_revenue(start_date, end_date):  # report krijgen over specifieke datum range
    sold = read_csv("sold.csv")

    total = 0  # zorgen dat je op 0 euro begint

    for row in sold:
        if row[0] == "id":
            continue  # header overslaan

        sell_date = datetime.strptime(row[3], DATE_FORMAT).date()  # datum omzetten naar date object

        if start_date <= sell_date <= end_date:  # verkoopdatum moet in de juiste periode vallen
            total += float(row[4])  # prijs optellen bij totaal

    return total  # resultaat totaal



# winst berekenen over een datum range
def report_profit(start_date, end_date):
    sold = read_csv("sold.csv")
    bought = read_csv("bought.csv")

   
    buy_prices = {
        row[0]: float(row[3])
        for row in bought
        if row[0] != "id"
    }

    revenue = 0  # totaal omzet
    cost = 0     # totaal inkoopkosten

    for row in sold:
        if row[0] == "id":
            continue  # header overslaan zoals eerder ook gedaan

        sell_date = datetime.strptime(row[3], DATE_FORMAT).date()

        
        if start_date <= sell_date <= end_date: #gebruik alleen data binnen de aangegeven periode
            revenue += float(row[4])  # verkoopprijs optellen
            cost += buy_prices.get(row[1], 0)  # inkoopprijs erbij

    return revenue - cost  # winst bepalen


def get_target_date(args): #dit wordt gebruikt om te zorgen dat de juiste datum wordt gebruikt die door de gebruiker bedoelt wordt
    today = get_today()

    if args.when == "today":
        return today
    elif args.when == "yesterday":
        return today - timedelta(days=1)
    else:
        return datetime.strptime(args.when, DATE_FORMAT).date()

def export_inventory_csv(): #dit geeft een csv met de inventory
    today = get_today()
    bought = read_csv("bought.csv")
    sold = read_csv("sold.csv")
    sold_ids = {row[1] for row in sold if row[0] != "id"}

    with open("inventory_export.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["product_name", "buy_price", "expiration_date"])
        for row in bought:
            if row[0] == "id":
                continue
            if row[0] in sold_ids:
                continue
            expiration_date = datetime.strptime(row[4], DATE_FORMAT).date()
            if expiration_date < today:
                continue
            writer.writerow([row[1], row[3], row[4]])


#Argparse instellen - geven van commands en argumentne 
parser = argparse.ArgumentParser(description="SuperPy - inventory system")
parser.add_argument("--advance-time", type=int, help="go to different days")

subparsers = parser.add_subparsers(dest="command")
# buy
buy = subparsers.add_parser("buy", help="record of a buy")
buy.add_argument("--product-name", help="Name of the product")
buy.add_argument("--price", type=float, help="Price in euros")
buy.add_argument("--expiration-date", help="Expiration date (YYYY-MM-DD)")

# sell
sell = subparsers.add_parser("sell", help="Record a  sale")
sell.add_argument("--product-name", help="Name of the product to sell")
sell.add_argument("--price", type=float, help="Sell price in euros")

# report
report = subparsers.add_parser("report", help="Generate a report")
report.add_argument("type", help="Type of report: inventory, revenue or profit")
report.add_argument("--from", dest="start_date", help="Start date (YYYY-MM-DD)")
report.add_argument("--to", dest="end_date", help="End date (YYYY-MM-DD)")

args = parser.parse_args()

#Hieronder begint de input van de gebruiker daadwerkelijk verwerkt te worden


def main():
    if args.advance_time:  # timetravel opnieuw ;)
        advance_time(args.advance_time)
        print("OK")
        exit()

    if args.command == "buy":  # gebruiker koopt
        buy_product(
            args.product_name,
            args.price,
            datetime.strptime(args.expiration_date, DATE_FORMAT).date()
        )
        print("OK")
        exit()

    if args.command == "sell":  # gebruiker verkoopt
        sell_product(args.product_name, args.price)
        exit()

    if args.command == "report":  # gebruiker maakt rapport

        if args.type == "inventory":
            report_inventory()
            export_near_expiry_discount()
            export_inventory_csv()

        elif args.type == "revenue":
            start = datetime.strptime(args.start_date, DATE_FORMAT).date()
            end = datetime.strptime(args.end_date, DATE_FORMAT).date()
            total = report_revenue(start, end)
            print(f"Revenue: €{total:.2f}")

        elif args.type == "profit":
            start = datetime.strptime(args.start_date, DATE_FORMAT).date()
            end = datetime.strptime(args.end_date, DATE_FORMAT).date()
            profit = report_profit(start, end)
            print(f"Profit: €{profit:.2f}")

        exit()
    



if __name__ == "__main__":
    main()