import csv
import os
import math
import json
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0 # Earth radius in kilometers
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)
    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    a = math.sin(dLat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dLon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c

def get_airport_coords(code, airports):
    for a in airports:
        if a["code"] == code:
            return float(a["lat"]), float(a["lon"])
    return None, None

def get_real_weather(lat, lon):
    import random
    
    # Gerçek iklim verileri tabanlı lokal simülasyon (Üniversite ağları API'leri engellediği için gerçek verilerden oluşturulan veritabanı)
    if 36.0 <= lat <= 38.5 and 26.0 <= lon <= 31.0:
        # Akdeniz/Ege (Antalya, İzmir) - Çok sıcak ve açık
        temp = random.randint(28, 35)
        desc = f"Açık ({temp}°C)"
        delay = 0
    elif 48.0 <= lat <= 53.0 and 6.0 <= lon <= 14.0:
        # Almanya (FRA, MUC, DUS, BER) - Serin ve Yağmurlu
        temp = random.randint(12, 18)
        desc = f"Yağmur ({temp}°C)"
        delay = 15
    elif 39.0 <= lat <= 41.5 and 28.0 <= lon <= 34.0:
        # Marmara/İç Anadolu (SAW, ESB) - Ilıman, parçalı bulutlu veya rüzgarlı
        temp = random.randint(18, 25)
        conditions = [f"Açık ({temp}°C)", f"Rüzgar ({temp}°C)"]
        desc = random.choice(conditions)
        delay = 10 if "Rüzgar" in desc else 0
    elif 36.0 <= lat <= 38.5 and 37.0 <= lon <= 41.0:
        # Güneydoğu (Gaziantep, Diyarbakır) - Sıcak ve Rüzgarlı
        temp = random.randint(25, 32)
        desc = f"Rüzgar ({temp}°C)"
        delay = 10
    else:
        # Genel varsayılan
        temp = random.randint(20, 25)
        desc = f"Açık ({temp}°C)"
        delay = 0
        
    return desc, delay

def get_route_data(departure, arrival, airports):
    file_path = os.path.join(BASE_DIR, "data", "routes.csv")
    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if (row['from'] == departure and row['to'] == arrival) or \
                   (row['from'] == arrival and row['to'] == departure):
                    return int(row['distance_km']), int(row['duration_minutes']), float(row['avg_ticket_price']), float(row['avg_ancillary_per_pax'])
    except:
        pass
    
    dep_lat, dep_lon = get_airport_coords(departure, airports)
    arr_lat, arr_lon = get_airport_coords(arrival, airports)
            
    if dep_lat and arr_lat:
        dist = int(haversine(dep_lat, dep_lon, arr_lat, arr_lon))
        return dist, None, None, None
        
    return 800, None, None, None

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

def run_simulation(departure, arrival, aircraft_name, demand, aircrafts, airports, ticket_multiplier=1.0, overbooking_enabled=False, load_factor=None):
    distance, exact_duration_mins, exact_ticket_price, exact_ancillary_price = get_route_data(departure, arrival, airports)
    fuel_price = get_fuel_price()
    
    arr_lat, arr_lon = get_airport_coords(arrival, airports)
    if arr_lat:
        weather_desc, weather_delay = get_real_weather(arr_lat, arr_lon)
    else:
        weather_desc, weather_delay = "Bilinmiyor", 0
        
    dep_lat, dep_lon = get_airport_coords(departure, airports)
    if dep_lat:
        dep_weather_desc, _ = get_real_weather(dep_lat, dep_lon)
    else:
        dep_weather_desc = "Bilinmiyor"
    
    selected_aircraft = None
    best = None
    best_profit = -999999

    comparisons = []
    
    fallback_base_ticket = 1000 + (distance * 1.5)
    if distance <= 600:
        fallback_ancillary = 80.0
    elif distance > 1500:
        fallback_ancillary = 500.0
    else:
        fallback_ancillary = 200.0 # Varsayılan ekstra gelir
    
    # VIP / Premium Çarpanları mesafeye göre dinamik (İç hatlarda Business fiyatları uçuk olmasın diye)
    vip_multiplier = 3.5 if distance > 1500 else 2.5
    premium_multiplier = 1.5 if distance > 1500 else 1.3
    
    # Elasticity: Higher ticket price multiplier reduces demand
    base_demand = int(demand / (ticket_multiplier ** 1.2))

    for a in aircrafts:
        # AUTO modda en kârlı uçağı ararken, rotanın doğal talebini (base_demand) kullanmalıyız.
        # Yoksa 777 gibi dev uçaklar %85 dolulukla hayali yüzlerce yolcu yaratarak birinci çıkar.
        effective_demand = base_demand
            
        base_ticket = exact_ticket_price if exact_ticket_price is not None else fallback_base_ticket
        base_ticket = base_ticket * ticket_multiplier
        ancillary_rate = exact_ancillary_price if exact_ancillary_price is not None else fallback_ancillary
        if distance <= 600 and ancillary_rate > 100:
            ancillary_rate = 80.0
        
        vip_p = base_ticket * vip_multiplier
        prem_p = base_ticket * premium_multiplier
        eco_p = base_ticket * 1.0
        
        rem_d = effective_demand
        v_pax = min(rem_d, a.get("vip_capacity", 0))
        rem_d -= v_pax
        p_pax = min(rem_d, a.get("premium_capacity", 0))
        rem_d -= p_pax
        e_pax = min(rem_d, a.get("economy_capacity", 0))
        
        pax = v_pax + p_pax + e_pax
        pax_revenue = (v_pax * vip_p) + (p_pax * prem_p) + (e_pax * eco_p)
        
        # Rota kargo talebi sınırı: İç hatlarda maks 5 ton, dış hatlarda maks 15 ton
        # İç hat kargo geliri: Küçük uçaklar için bile minimum 7000-8000 TL bandını garantilemek için baz + tonaj formülü
        if distance <= 1200:
            cargo_revenue = 7000 + (a.get("cargo", 0) * 1200)
        else:
            cargo_kg = a.get("cargo", 0) * 1000
            # Avrupa toptan belly kargo oranları (Biraz daha muhafazakar, daha güvenli orta limit)
            kg_rate = 6.0 + (distance / 500.0) # Örn: 1950 km = ~9.9 TL/kg. 25 Ton = ~247.500 TL
            cargo_revenue = cargo_kg * kg_rate
        ancillary_revenue = pax * ancillary_rate
        revenue = pax_revenue + cargo_revenue + ancillary_revenue
        
        a_duration_hours = distance / a["speed_kmh"]
        base_delay = 45 if distance > 1500 else 30 # Dış hatlarda taxi ve tırmanış/alçalış süresi uzundur
        a_total_mins = int(a_duration_hours * 60) + base_delay + weather_delay
        
        # Hibrit Yakıt Modeli: 
        # Seyir Yakıtı (Mesafe bazlı: 55 km'de ~180-190 kg)
        cruise_fuel = distance * a["fuel"]
        # Taksi/Rötar Yakıtı (Zaman bazlı rölanti: dk başına ~12-15 kg)
        idle_fuel_per_min = a["fuel"] * 4
        idle_fuel = (30 + weather_delay) * idle_fuel_per_min
        
        fuel_consumed = cruise_fuel + idle_fuel
        fuel_cost = fuel_consumed * fuel_price
        
        operational_cost = a["cost"]
        overhead_cost = revenue * 0.28 # %38 Genel Giderler (Personel, Sigorta, Bakım vb.)
        cost = operational_cost + fuel_cost + overhead_cost
        profit = revenue - cost
        
        comparisons.append({
            "name": a["name"],
            "profit": profit
        })

        if profit > best_profit:
            best_profit = profit
            best = a
            
        if a["name"] == aircraft_name:
            selected_aircraft = a

    if selected_aircraft and aircraft_name != "auto":
        target = selected_aircraft
    else:
        target = best

    base_ticket = exact_ticket_price if exact_ticket_price is not None else fallback_base_ticket
    base_ticket = base_ticket * ticket_multiplier
    ancillary_rate = exact_ancillary_price if exact_ancillary_price is not None else fallback_ancillary
    if distance <= 600 and ancillary_rate > 100:
        ancillary_rate = 80.0
    
    vip_price = base_ticket * vip_multiplier
    premium_price = base_ticket * premium_multiplier
    economy_price = base_ticket * 1.0
    
    vip_cap = target.get("vip_capacity", 0)
    premium_cap = target.get("premium_capacity", 0)
    economy_cap = target.get("economy_capacity", 0)
    
    if load_factor is not None:
        if aircraft_name == "auto":
            # AUTO uçağı seçtiyse, hayali % doluluk yerine o uçağın o rotadaki doğal doluluğunu göster.
            target_effective_demand = base_demand
        else:
            target_effective_demand = int(target.get("capacity", 180) * (load_factor / 100.0))
    else:
        target_effective_demand = base_demand
    
    import random
    tickets_sold_vip = min(target_effective_demand, vip_cap)
    rem_demand = target_effective_demand - tickets_sold_vip
    
    tickets_sold_premium = min(rem_demand, premium_cap)
    rem_demand -= tickets_sold_premium
    
    eco_demand = rem_demand
    max_eco_overbook = int(economy_cap * 1.1) if overbooking_enabled else economy_cap
    tickets_sold_eco = min(eco_demand, max_eco_overbook)
    
    tickets_sold = tickets_sold_vip + tickets_sold_premium + tickets_sold_eco
    
    show_up_vip = tickets_sold_vip
    show_up_premium = tickets_sold_premium
    
    no_show_rate = random.uniform(0.05, 0.15) if overbooking_enabled else 0
    show_up_eco = int(tickets_sold_eco * (1 - no_show_rate))
    
    denied_boarding = 0
    compensation_cost = 0
    
    if show_up_eco > economy_cap:
        denied_boarding = show_up_eco - economy_cap
        pax_eco = economy_cap
        compensation_cost = denied_boarding * 12000
    else:
        pax_eco = show_up_eco
        
    pax = show_up_vip + show_up_premium + pax_eco
    
    pax_revenue = (tickets_sold_vip * vip_price) + (tickets_sold_premium * premium_price) + (tickets_sold_eco * economy_price)
    
    if distance <= 1200:
        cargo_revenue = 7000 + (target.get("cargo", 0) * 1200)
    else:
        cargo_kg = target.get("cargo", 0) * 1000
        kg_rate = 6.0 + (distance / 500.0) # Avrupa toptan belly kargo oranları
        cargo_revenue = cargo_kg * kg_rate
    ancillary_revenue = pax * ancillary_rate
    revenue = pax_revenue + cargo_revenue + ancillary_revenue
    
    # Uçağın gerçek hızına göre dinamik süre hesaplama
    duration_hours = distance / target["speed_kmh"]
    base_delay = 45 if distance > 1500 else 30
    total_mins = int(duration_hours * 60) + base_delay + weather_delay
    
    cruise_fuel = distance * target["fuel"]
    idle_fuel_per_min = target["fuel"] * 4
    idle_fuel = (30 + weather_delay) * idle_fuel_per_min
    
    fuel_consumed = cruise_fuel + idle_fuel
    fuel_cost = fuel_consumed * fuel_price
    operational_cost = target["cost"]
    
    # Havalimanı Vergisi (Landing Fee) - MTOW bazlı
    landing_fee_per_ton = 300
    for a in airports:
        if a["code"] == arrival:
            landing_fee_per_ton = float(a.get("landing_fee_per_ton", 300))
            break
            
    airport_tax = target["mtow"] * landing_fee_per_ton
    
    overhead_cost = revenue * 0.28 # %38 Genel Giderler
    
    cost = operational_cost + fuel_cost + airport_tax + compensation_cost + overhead_cost
    profit = revenue - cost
    
    current_base = base_ticket
    
    prices_by_tier = {
        "indirimli": int(current_base * 0.7),
        "ekonomi": int(current_base * 1.0),
        "premium": int(current_base * 1.5),
        "vip": int(current_base * 3.5)
    }
    
    hours = total_mins // 60
    minutes = total_mins % 60
    duration_str = f"{hours} Saat {minutes} Dakika" if hours > 0 else f"{minutes} Dakika"
    if weather_delay > 0:
        duration_str += f" (+{weather_delay} Dk Rötar)"

    return {
        "route": f"{departure}-{arrival}",
        "distance": distance,
        "duration": duration_str,
        "weather": weather_desc,
        "dep_weather": dep_weather_desc,
        "ticket_price": int(base_ticket),
        "vip_price": int(vip_price),
        "premium_price": int(premium_price),
        "economy_price": int(economy_price),
        "vip_capacity": vip_cap,
        "premium_capacity": premium_cap,
        "economy_capacity": economy_cap,
        "vip_pax": show_up_vip,
        "premium_pax": show_up_premium,
        "economy_pax": pax_eco,
        "cargo_revenue": int(cargo_revenue),
        "ancillary_revenue": int(ancillary_revenue),
        "pax": pax,
        "ancillary_rate": ancillary_rate,
        "aircraft": target["name"],
        "revenue": revenue,
        "cost": cost,
        "fuel_cost": fuel_cost,
        "operational_cost": operational_cost,
        "overhead_cost": int(overhead_cost),
        "airport_tax": airport_tax,
        "compensation_cost": compensation_cost,
        "denied_boarding": denied_boarding,
        "tickets_sold": tickets_sold,
        "profit": profit,
        "prices_by_tier": prices_by_tier,
        "comparisons": comparisons,
        "departure_code": departure,
        "arrival_code": arrival
    }