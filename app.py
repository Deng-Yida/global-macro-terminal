from flask import Flask, render_template, jsonify
import requests
import time

app = Flask(__name__)

# ====================================
# COUNTRY DATABASE
# ====================================

COUNTRIES = {
    "USA": {"code": "US", "lat": [38, -97]},
    "China": {"code": "CN", "lat": [35, 103]},
    "Singapore": {"code": "SG", "lat": [1.35, 103.8]},
    "Japan": {"code": "JP", "lat": [36, 138]},
    "Germany": {"code": "DE", "lat": [51, 10]},
    "United Kingdom": {"code": "GB", "lat": [55, -3]},
    "Hong Kong": {"code": "HK", "lat": [22.3193, 114.1694]},
    "South Korea": {"code": "KR", "lat": [36.5, 127.8]},
    "India": {"code": "IN", "lat": [21, 78]},
    "France": {"code": "FR", "lat": [46, 2]}
}

# ====================================
# CACHE
# ====================================

macro_cache = {"data": [], "last_updated": 0}
btc_cache = {"data": None, "last_updated": 0}

CACHE_DURATION = 3600
BTC_CACHE_DURATION = 300  # 5 min

# ====================================
# WORLD BANK FETCH
# ====================================

def fetch_indicator(country, indicator):
    url = f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?format=json&per_page=20"

    try:
        res = requests.get(url, timeout=10)
        data = res.json()

        if len(data) < 2:
            return []

        return data[1]

    except:
        return []


def latest_value(data):
    for item in data:
        if item["value"] is not None:
            return item["value"]
    return None

# ====================================
# BITCOIN PRICE (CLEAN + RELIABLE)
# ====================================

def get_btc():
    now = time.time()

    if btc_cache["data"] and (now - btc_cache["last_updated"] < BTC_CACHE_DURATION):
        return btc_cache["data"]

    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
        res = requests.get(url, timeout=10).json()

        btc = res.get("bitcoin", {}).get("usd")

        result = {"btc": btc}

        btc_cache["data"] = result
        btc_cache["last_updated"] = now

        return result

    except Exception as e:
        print("BTC error:", e)
        return {"btc": None}

# ====================================
# MACRO DATA BUILDER
# ====================================

def build_macro_data():
    result = []

    for name, info in COUNTRIES.items():
        code = info["code"]

        gdp_data = fetch_indicator(code, "NY.GDP.MKTP.CD")
        inflation_data = fetch_indicator(code, "FP.CPI.TOTL.ZG")
        interest_data = fetch_indicator(code, "FR.INR.RINR")

        years = []
        values = []

        for item in reversed((gdp_data or [])[:10]):
            if item["value"] is not None:
                years.append(item["date"])
                values.append(item["value"])

        result.append({
            "name": name,
            "gdp": latest_value(gdp_data),
            "inflation": latest_value(inflation_data),
            "interest": latest_value(interest_data),
            "lat": info["lat"],
            "years": years,
            "values": values
        })

    return result

# ====================================
# ROUTES
# ====================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/macro")
def macro():
    now = time.time()

    if now - macro_cache["last_updated"] > CACHE_DURATION:
        macro_cache["data"] = build_macro_data()
        macro_cache["last_updated"] = now

    return jsonify(macro_cache["data"])


@app.route("/api/commodities")
def commodities():
    return jsonify(get_btc())

# ====================================
# RUN
# ====================================

if __name__ == "__main__":
    app.run(debug=True)