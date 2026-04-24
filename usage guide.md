Superpy is een tool om voorraad en in- en verkoop bij te houden voor een supermarkt via de command line.
Binnen het programma zitten een aantal functies om de gebruiker in staat te stellen dit te gebruiken. Deze usage guide neemt je mee in belangrijke aspecten van Superpy.

In grote lijnen werkt het als volgt:

Inkoop (buy)

Er wordt een product gekocht en in de voorraad geplaatst.
def buy_product(product_name, price, expiration_date):
    today = get_today()
    file_exists = len(read_csv("bought.csv")) > 0

    with open("bought.csv", "a", newline="") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["id", "product_name", "buy_date", "buy_price", "expiration_date"])
        writer.writerow([
            get_next_id("bought.csv"),
            product_name,
            today.strftime(DATE_FORMAT),
            price,
            expiration_date.strftime(DATE_FORMAT)
        ])
Nieuwe aankopen worden in een CSV-bestand geplaatst, waarbij er gecheckt wordt of de header aanwezig is. Daarna krijgen ze een unieke ID zodat deze gematcht kan worden in een later stadium met een item dat verkocht is. De huidige datum wordt gekoppeld aan een fictieve tijd. Dit kan later worden opgenomen in een rapport.



Verkoop (sell)
Dezelfde logica bij de inkoop wordt ook toegepast bij de verkoop. Hierbij wordt er een extra feature toegekend aan producten die bijna over datum zijn.

if row[1] == product_name and bought_id not in sold_ids and expiration_date >= today:
    days_left = (expiration_date - today).days

    if days_left <= 1:
        price = round(price * 0.65, 2)
        print(f"Discount applied! New price: €{price}")

Row(1) geeft het product weer en als het aantal dagen over kleiner of gelijk is aan 1, krijgt het product korting, net zoals in andere supermarkten. Een product kan maar één keer verkocht worden, omdat elk product aan een unieke ID gekoppeld is.

Datum (time travel)

Er wordt gewerkt met een fictieve datum, die is opgeslagen in het bestand current_date.txt. De datum wordt geregeld via get_today.

def get_today():
    try:
        with open("current_date.txt", "r") as file:
            date_string = file.read().strip()

        return datetime.strptime(date_string, DATE_FORMAT).date()

    except:
        today = date.today()
        set_today(today)
        return today

Dit is de tijdsbron. Als er binnen het current_date.txt-bestand een fout optreedt wordt automatisch de huidige datum gebruikt. Alle functies (inkoop, verkoop en rapporten) werken op basis van deze fictieve datum en niet op de echte datum.

Report

table = Table(title="Inventory")
table.add_column("Product")
table.add_column("Price")
table.add_column("Expiry")

for item in inventory:
    table.add_row(
        item[0],
        f"€{item[1]:.2f}",
        item[2].strftime(DATE_FORMAT)
    )

console.print(table)


JSON file
Discount report
with open("discount_report.json", "w") as f:
    json.dump(discount_items, f, indent=4)

Hiermee worden producten opgeslagen die bijna verlopen zijn en korting krijgen. Dit kan bijvoorbeeld gebruikt worden voor iets als Too Good To Go, omdat dit inzicht geeft in producten die bijna verlopen zijn.


Argparse (command structure)
Om de verschillende functies binnen SuperPy te gebruiken wordt argparse gebruikt. Dit zorgt ervoor dat je via de command line commando’s kunt geven aan het programma.

parser = argparse.ArgumentParser(description="SuperPy - inventory system")
parser.add_argument("--advance-time", type=int, help="go to different days")

subparsers = parser.add_subparsers(dest="command")

buy = subparsers.add_parser("buy", help="record of a buy")
buy.add_argument("--product-name", help="Name of the product")
buy.add_argument("--price", type=float, help="Price in euros")
buy.add_argument("--expiration-date", help="Expiration date (YYYY-MM-DD)")

sell = subparsers.add_parser("sell", help="Record a sale")
sell.add_argument("--product-name", help="Name of the product to sell")
sell.add_argument("--price", type=float, help="Sell price in euros")

report = subparsers.add_parser("report", help="Generate a report")
report.add_argument("type", help="Type of report: inventory, revenue or profit")
report.add_argument("--from", dest="start_date", help="Start date (YYYY-MM-DD)")
report.add_argument("--to", dest="end_date", help="End date (YYYY-MM-DD)")
args = parser.parse_args()

Het systeem is opgebouwd uit een hoofdparser en subparsers: hoofdparser voor globale functies zoals time travel en subparsers voor buy, sell en report acties. Elke command heeft zijn eigen argumenten die vervolgens worden omgezet in bruikbare data.

Commando’s

De commando’s vormen de input voor het systeem. Meestal gebruik je SuperPy volgens een vaste flow. Eerst koop je producten, daarna kun je eventueel de tijd vooruit zetten om te testen met houdbaarheid, en daarna verkoop je producten en maak je een rapport om te zien wat je voorraad, omzet en winst is.

Je begint met het kopen van een product dat in de voorraad wordt geplaatst.

python superpy.py buy --product-name milk --price 1.50 --expiration-date 2026-04-30
Dit zorgt ervoor dat het product in bought.csv komt te staan met een unieke ID en de datum waarop het is gekocht.

Daarna kun je eventueel de tijd vooruit zetten als je wilt testen hoe het systeem omgaat met verlopen producten of bijna verlopen producten.
python superpy.py --advance-time 3

Hiermee schuif je de fictieve datum 3 dagen vooruit.

Als je daarna een product verkoopt, wordt het uit de voorraad gehaald en opgeslagen in sold.csv.

python superpy.py sell --product-name milk --price 2.00

Als het product bijna over datum is, wordt er automatisch korting toegepast en zie je dat direct terug in de output.

Tot slot kun je een rapport draaien om te zien wat er in je systeem gebeurt.

Inventory:
python superpy.py report inventory

Revenue:
python superpy.py report revenue --from 2026-04-01 --to 2026-04-30

Profit:
python superpy.py report profit --from 2026-04-01 --to 2026-04-30

Samengevat gebruik je SuperPy dus eigenlijk altijd op dezelfde manier: je koopt producten, je beheert tijd, je verkoopt producten en daarna kijk je in je rapporten om te zien hoe alles ervoor staat.