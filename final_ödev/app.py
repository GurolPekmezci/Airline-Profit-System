from flask import Flask, render_template, request
from models.simulation import run_simulation
import csv
import os

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_airports():
    airports = []
    file_path = os.path.join(BASE_DIR, "data", "airports.csv")
    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                airports.append(row)
    except Exception as e:
        print(f"Error reading airports.csv: {e}")
    return airports

def get_aircrafts():
    aircrafts = []
    file_path = os.path.join(BASE_DIR, "data", "aircraft.csv")
    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                aircrafts.append({
                    "name": row["name"],
                    "capacity": int(row["capacity"]),
                    "vip_capacity": int(row.get("vip_capacity", 0)),
                    "premium_capacity": int(row.get("premium_capacity", 0)),
                    "economy_capacity": int(row.get("economy_capacity", 0)),
                    "cost": float(row["cost_per_flight"]),
                    "fuel": float(row["fuel_kg_per_km"]),
                    "speed_kmh": int(row["speed_kmh"]),
                    "cargo": float(row["cargo_capacity_tons"]),
                    "mtow": float(row.get("mtow_tons", 0))
                })
    except Exception as e:
        print(f"Error reading aircraft.csv: {e}")
    return aircrafts

def get_demand_data(departure, arrival, season):
    file_path = os.path.join(BASE_DIR, "data", "passanger_demand.csv")
    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Check both directions AYT-FRA or FRA-AYT
                if row['route'] == f"{departure}-{arrival}" or row['route'] == f"{arrival}-{departure}":
                    return int(row[season])
    except:
        pass
    # Fallback default demand if route not found
    return 150 if season == 'summer' else 80

def get_routes():
    routes = []
    file_path = os.path.join(BASE_DIR, "data", "routes.csv")
    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                routes.append(row)
    except Exception as e:
        print(f"Error reading routes.csv: {e}")
    return routes

def get_fuel_price():
    file_path = os.path.join(BASE_DIR, "data", "fuel_prices.csv")
    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                return float(row["fuel_price_per_kg"])
    except:
        pass
    return 40.0

def get_exchange_rates():
    rates = {"USD_TRY": 32.25, "EUR_TRY": 35.0} # Fallback values
    try:
        req_usd = urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/TRY=X', headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_usd, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            rates["USD_TRY"] = round(data['chart']['result'][0]['meta']['regularMarketPrice'], 2)
            
        req_eur = urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/EURTRY=X', headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_eur, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            rates["EUR_TRY"] = round(data['chart']['result'][0]['meta']['regularMarketPrice'], 2)
    except Exception as e:
        print(f"Error fetching exchange rates from Yahoo: {e}")
    return rates

@app.route("/")
def home():
    airports = get_airports()
    aircrafts = get_aircrafts()
    routes = get_routes()
    fuel_price = get_fuel_price()
    rates = get_exchange_rates()
    return render_template("index.html", airports=airports, aircrafts=aircrafts, routes=routes, fuel_price=fuel_price, rates=rates)

@app.route("/simulate", methods=["POST"])
def simulate():
    departure = request.form.get("departure", "AYT")
    arrival = request.form.get("arrival", "FRA")
    aircraft = request.form.get("aircraft", "auto")
    season = request.form.get("season", "summer")
    overbooking_enabled = request.form.get("overbooking") == "yes"
    
    load_factor_str = request.form.get("load_factor")
    load_factor = int(load_factor_str) if load_factor_str else None
    
    demand = get_demand_data(departure, arrival, season)

    # Dinamik Sezon Çarpanı (Yazın biletler %25 pahalı, kışın %10 indirimli)
    ticket_multiplier = 1.25 if season == "summer" else 0.9

    aircrafts = get_aircrafts()
    airports = get_airports()
    
    result = run_simulation(departure, arrival, aircraft, demand, aircrafts, airports, ticket_multiplier, overbooking_enabled, load_factor)
    result["season"] = "Yaz Sezonu" if season == "summer" else "Kış Sezonu"
    result["demand"] = demand
    
    routes = get_routes()
    fuel_price = get_fuel_price()
    rates = get_exchange_rates()
    
    result["capacity"] = next((a["capacity"] for a in aircrafts if a["name"] == result["aircraft"]), 180)
    result["profit_usd"] = int(result["profit"] / rates["USD_TRY"])
    result["profit_eur"] = int(result["profit"] / rates["EUR_TRY"])
    
    return render_template("index.html", result=result, airports=airports, aircrafts=aircrafts, routes=routes, fuel_price=fuel_price, rates=rates)

from flask import redirect, url_for
@app.route("/update_fuel", methods=["POST"])
def update_fuel():
    brent_price = request.form.get("brent_price")
    if brent_price:
        file_path = os.path.join(BASE_DIR, "data", "fuel_prices.csv")
        try:
            # Varil başına USD fiyatını, litre ve kur dönüşümüyle ortalama KG başına TL'ye çeviriyoruz
            # Örn: 80 USD -> ~32 TL/kg
            tl_per_kg = float(brent_price) * 0.4
            with open(file_path, mode='w', encoding='utf-8', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["fuel_price_per_kg"])
                writer.writerow([round(tl_per_kg, 2)])
        except Exception as e:
            print(f"Error writing fuel_prices.csv: {e}")
    return redirect(url_for('home'))

import urllib.request
import json

@app.route("/fetch_live_fuel")
def fetch_live_fuel():
    file_path = os.path.join(BASE_DIR, "data", "fuel_prices.csv")
    try:
        req = urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/BZ=F', headers={'User-Agent': 'Mozilla/5.0'})
        res = urllib.request.urlopen(req, timeout=5)
        data = json.loads(res.read())
        usd_price = data['chart']['result'][0]['meta']['regularMarketPrice']
        tl_per_kg = float(usd_price) * 0.4
        
        with open(file_path, mode='w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["fuel_price_per_kg"])
            writer.writerow([round(tl_per_kg, 2)])
    except Exception as e:
        print(f"Error fetching live fuel: {e}")
    
    return redirect(url_for('home'))

if __name__ == "__main__":
    app.run(debug=True)