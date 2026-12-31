import os
import re
import certifi
import airportsdata
import pycountry
from dotenv import load_dotenv
import requests
import unicodedata


load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

DEFAULT_ORIGIN_IATA = os.getenv("DEFAULT_ORIGIN_IATA", "DAC")

BASE_URL = "https://api.aviationstack.com/v1/flights"

AIRPORTS = airportsdata.load("IATA")

COUNTRY_ALIASES = {
    # United States
    "usa": "US",
    "u.s.a": "US",
    "u.s.": "US",
    "us": "US",
    "america": "US",
    "united states": "US",
    "united states of america": "US",
    # United Kingdom
    "uk": "GB",
    "u.k.": "GB",
    "great britain": "GB",
    "britain": "GB",
    "england": "GB",
    "scotland": "GB",
    "wales": "GB",
    "northern ireland": "GB",
    # India
    "india": "IN",
    "bharat": "IN",
    "hindustan": "IN",
    # Canada
    "canada": "CA",
    # Australia
    "australia": "AU",
    "aussie": "AU",
    # Europe
    "germany": "DE",
    "deutschland": "DE",
    "france": "FR",
    "italy": "IT",
    "spain": "ES",
    "portugal": "PT",
    "netherlands": "NL",
    "holland": "NL",
    "belgium": "BE",
    "switzerland": "CH",
    "sweden": "SE",
    "norway": "NO",
    "denmark": "DK",
    "finland": "FI",
    "ireland": "IE",
    "austria": "AT",
    "poland": "PL",
    "greece": "GR",
    "turkey": "TR",
    "Türkiye": "TR",
    "ukraine": "UA",
    "russia": "RU",
    # Asia
    "china": "CN",
    "japan": "JP",
    "south korea": "KR",
    "korea": "KR",
    "north korea": "KP",
    "singapore": "SG",
    "malaysia": "MY",
    "indonesia": "ID",
    "thailand": "TH",
    "vietnam": "VN",
    "philippines": "PH",
    "pakistan": "PK",
    "bangladesh": "BD",
    "nepal": "NP",
    "sri lanka": "LK",
    "myanmar": "MM",
    "burma": "MM",
    "afghanistan": "AF",
    "iran": "IR",
    "iraq": "IQ",
    "saudi arabia": "SA",
    "uae": "AE",
    "u.a.e.": "AE",
    "united arab emirates": "AE",
    "qatar": "QA",
    "kuwait": "KW",
    "oman": "OM",
    "bahrain": "BH",
    "israel": "IL",
    # Africa
    "south africa": "ZA",
    "egypt": "EG",
    "nigeria": "NG",
    "kenya": "KE",
    "ethiopia": "ET",
    "morocco": "MA",
    "ghana": "GH",
    "tanzania": "TZ",
    "uganda": "UG",
    "algeria": "DZ",
    "tunisia": "TN",
    # North and South America
    "mexico": "MX",
    "brazil": "BR",
    "argentina": "AR",
    "chile": "CL",
    "colombia": "CO",
    "peru": "PE",
    "venezuela": "VE",
    "ecuador": "EC",
    "bolivia": "BO",
    "paraguay": "PY",
    "uruguay": "UY",
    "cuba": "CU",
    "jamaica": "JM",
    "panama": "PA",
    "costa rica": "CR",
    # Other
    "new zealand": "NZ",
    "fiji": "FJ",
    "iceland": "IS",
    "luxembourg": "LU",
    "malta": "MT",
    "cyprus": "CY",
}

COUNTRY_MAIN_AIRPORT = {
    "IN": "DEL",
    "US": "JFK",
    "GB": "LHR",
    "CA": "YYZ",
    "AU": "SYD",
    "DE": "FRA",
    "FR": "CDG",
    "IT": "FCO",
    "ES": "MAD",
    "NL": "AMS",
    "CH": "ZRH",
    "SG": "SIN",
    "JP": "NRT",
    "CN": "PEK",
    "AE": "DXB",
    "SA": "RUH",
    "QA": "DOH",
    "BD": "DAC",
    "PK": "KHI",
    "NP": "KTM",
    "LK": "CMB",
    "TH": "BKK",
    "MY": "KUL",
    "ID": "CGK",
    "KR": "ICN",
    "NZ": "AKL",
    "ZA": "JNB",
    "BR": "GRU",
    "MX": "MEX",
    "TR": "IST",
    "RU": "SVO",
}

CITY_AIRPORTS = {
    # India
    "delhi": "DEL",
    "new delhi": "DEL",
    "mumbai": "BOM",
    "bangalore": "BLR",
    "bengaluru": "BLR",
    "hyderabad": "HYD",
    "chennai": "MAA",
    "kolkata": "CCU",
    "pune": "PNQ",
    "ahmedabad": "AMD",
    "goa": "GOI",
    "kochi": "COK",
    "jaipur": "JAI",
    "lucknow": "LKO",
    "varanasi": "VNS",
    "patna": "PAT",
    "indore": "IDR",
    "nagpur": "NAG",
    "amritsar": "ATQ",
    "srinagar": "SXR",
    "chandigarh": "IXC",
    "guwahati": "GAU",
    "dehradun": "DED",
    "raipur": "RPR",
    "ranchi": "IXR",
    "jammu": "IXJ",
    "coimbatore": "CJB",
    "mangalore": "IXE",
    "visakhapatnam": "VTZ",
    "trivandrum": "TRV",
    # USA
    "new york": "JFK",
    "los angeles": "LAX",
    "san francisco": "SFO",
    "chicago": "ORD",
    "miami": "MIA",
    "dallas": "DFW",
    "houston": "IAH",
    "washington": "IAD",
    "las vegas": "LAS",
    "seattle": "SEA",
    "atlanta": "ATL",
    "boston": "BOS",
    "denver": "DEN",
    "orlando": "MCO",
    # UK
    "london": "LHR",
    "manchester": "MAN",
    "birmingham": "BHX",
    "edinburgh": "EDI",
    "glasgow": "GLA",
    # UAE
    "dubai": "DXB",
    "abu dhabi": "AUH",
    "sharjah": "SHJ",
    # Asia
    "singapore": "SIN",
    "tokyo": "HND",
    "hong kong": "HKG",
    "bangkok": "BKK",
    "kuala lumpur": "KUL",
    "jakarta": "CGK",
    "seoul": "ICN",
    "beijing": "PEK",
    "shanghai": "PVG",
    "doha": "DOH",
    "riyadh": "RUH",
    "jeddah": "JED",
    "karachi": "KHI",
    "lahore": "LHE",
    "dhaka": "DAC",
    "kathmandu": "KTM",
    "colombo": "CMB",
    # Europe
    "paris": "CDG",
    "frankfurt": "FRA",
    "munich": "MUC",
    "amsterdam": "AMS",
    "rome": "FCO",
    "madrid": "MAD",
    "barcelona": "BCN",
    "zurich": "ZRH",
    "istanbul": "IST",
    "moscow": "SVO",
    "lisbon": "LIS",
    "athens": "ATH",
    # Australia
    "sydney": "SYD",
    "melbourne": "MEL",
    "perth": "PER",
    "brisbane": "BNE",
    "auckland": "AKL",
}


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    stop_words = {
        "flight", "flights", "ticket", "tickets", "trip", "travel", "plan",
        "complete", "days", "day", "including", "hotel", "hotels",
        "sightseeing", "under", "budget", "info", "information",
    }
    return " ".join(w for w in text.split() if w not in stop_words)

def find_locations(query: str):
    """(preposition, name) pairs, query ke order mein"""
    names = list(COUNTRY_ALIASES) + list(CITY_AIRPORTS)
    names += [c.name for c in pycountry.countries if len(c.name) >= 4]
    names = {clean_text(n) for n in names} - {"", "us"}
    joined = "|".join(map(re.escape, sorted(names, key=len, reverse=True)))
    pattern = rf"(?:\b(from|to)\s+)?\b({joined})\b"
    return re.findall(pattern, clean_text(query))



def country_name_to_code(text: str):
    text = clean_text(text)

    if not text:
        return None

    # Exact aliases
    for alias, code in COUNTRY_ALIASES.items():
        if text == clean_text(alias):
            return code

    # Exact country name or ISO code
    try:
        country = pycountry.countries.lookup(text)
        return country.alpha_2
    except LookupError:
        pass

    # Detect country names inside longer text
    matches = []

    for alias, code in COUNTRY_ALIASES.items():
        alias = clean_text(alias)

        if alias and re.search(rf"\b{re.escape(alias)}\b", text):
            matches.append((len(alias), code))

    for country in pycountry.countries:
        name = clean_text(country.name)

        if name and re.search(rf"\b{re.escape(name)}\b", text):
            matches.append((len(name), country.alpha_2))

    if matches:
        matches.sort(reverse=True)
        return matches[0][1]

    return None


def airport_country_matches(airport: dict, country_code: str) -> bool:

    airport_country = str(airport.get("country", "")).upper().strip()

    if airport_country == country_code.upper():
        return True

    country = pycountry.countries.get(alpha_2=country_code.upper())

    if country:
        return airport_country.lower() == country.name.lower()

    return False


def get_best_airport_for_country(country_code: str):

    preferred = COUNTRY_MAIN_AIRPORT.get(country_code.upper())

    if preferred and preferred in AIRPORTS:
        return preferred

    candidates = []

    for iata, airport in AIRPORTS.items():
        if not iata:
            continue

        if airport_country_matches(airport, country_code):
            name = str(airport.get("name", "")).lower()
            city = str(airport.get("city", "")).lower()

            score = 0

            if "international" in name:
                score += 50

            if "intl" in name:
                score += 40

            if "capital" in name:
                score += 20

            if city:
                score += 5
            candidates.append((score, iata))


    if not candidates:
        return None

    candidates.sort(reverse=True)

    return candidates[0][1]


def find_location_mentions(query: str):
    """Finds country or city names inside a natural language query"""

    q = query.lower()
    mentions = []

    for alias in COUNTRY_ALIASES:
        if re.search(rf"\b{re.escape(alias)}\b", q):
            mentions.append(alias)

    # country names from pycountry
    for country in pycountry.countries:
        name = country.name.lower()
        if len(name) >= 4 and re.search(rf"\b{re.escape(name)}\b", q):
            mentions.append(name)
    for city in CITY_AIRPORTS:
        if re.search(rf"\b{re.escape(city)}\b", q):
            mentions.append(city)
    unique_mentions = []
    for item in mentions:
        if item not in unique_mentions:
            unique_mentions.append(item)

    return unique_mentions


def resolve_location_to_iata(location: str):
    if not location:
        return None
    raw = location.strip()

    if (re.fullmatch(r"[A-Z]{3}", raw) and raw in AIRPORTS
            and raw.lower() not in COUNTRY_ALIASES):
        return raw

    name = clean_text(raw)
    if not name:
        return None
    if name in CITY_AIRPORTS:
        return CITY_AIRPORTS[name]

    country_code = country_name_to_code(name)
    if country_code:
        airport = get_best_airport_for_country(country_code)
        if airport:
            return airport

    if len(name) == 3 and name.upper() in AIRPORTS:
        return name.upper()

def parse_route(query: str):
    codes = [c for c in re.findall(r"\b[A-Z]{3}\b", query)
             if c in AIRPORTS and c.lower() not in COUNTRY_ALIASES]
    if len(codes) >= 2:
        return codes[0], codes[1]

    dep = arr = None
    rest = []
    for prep, name in find_locations(query):
        if prep == "from" and not dep:
            dep = name
        elif prep == "to" and not arr:
            arr = name
        else:
            rest.append(name)

    if not dep and not arr:
        if len(rest) >= 2:
            dep, arr = rest[0], rest[1]
        elif rest:
            dep, arr = DEFAULT_ORIGIN_IATA, rest[0]
    else:
        if not arr and rest:
            arr = rest.pop(0)
        if not dep and rest:
            dep = rest.pop(0)

    return resolve_location_to_iata(dep), resolve_location_to_iata(arr)


def format_flight(flight: dict):
    airline = flight.get("airline", {}).get("name") or "Unknown airline"
    flight_number = flight.get("flight", {}).get("iata") or "Unknown flight number"
    status = flight.get("flight_status") or "Unknown"

    dep = flight.get("departure", {}) or {}
    arr = flight.get("arrival", {}) or {}

    # Departure details
    dep_airport = dep.get("airport") or "Unknown departure airport"
    dep_iata = dep.get("iata") or "Unknown"
    dep_terminal = dep.get("terminal") or "N/A"
    dep_gate = dep.get("gate") or "N/A"
    dep_scheduled = dep.get("scheduled") or "Unknown"
    dep_delay = dep.get("delay")
    dep_delay_text = f"{dep_delay} minutes" if dep_delay is not None else "N/A"

    # Arrival details
    arr_airport = arr.get("airport") or "Unknown arrival airport"
    arr_iata = arr.get("iata") or "Unknown"
    arr_terminal = arr.get("terminal") or "N/A"
    arr_gate = arr.get("gate") or "N/A"
    arr_scheduled = arr.get("scheduled") or "Unknown"
    arr_delay = arr.get("delay")
    arr_delay_text = f"{arr_delay} minutes" if arr_delay is not None else "N/A"

    return f"""
Airline: {airline}
Flight: {flight_number}
Status: {status}

Departure:
- Airport: {dep_airport}
- IATA: {dep_iata}
- Terminal: {dep_terminal}
- Gate: {dep_gate}
- Scheduled: {dep_scheduled}
- Delay: {dep_delay_text}

Arrival:
- Airport: {arr_airport}
- IATA: {arr_iata}
- Terminal: {arr_terminal}
- Gate: {arr_gate}
- Scheduled: {arr_scheduled}
- Delay: {arr_delay_text}
""".strip()

def search_flight(query: str, limit: int = 10):

    if not API_KEY:
        return "Flight API error: API key is missing."

    dep_iata, arr_iata = parse_route(query)

    params = {
        "access_key": API_KEY,
        "limit": min(limit, 100),
    }

    if dep_iata:
        params["dep_iata"] = dep_iata

    if arr_iata:
        params["arr_iata"] = arr_iata

    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.RequestException as e:
        return f"Flight API request failed: {e}"

    except ValueError:
        return "Flight API returned invalid JSON."

    if "error" in data:
        error = data["error"]

        return (
            "Flight API error:\n"
            f"Code: {error.get('code', 'Unknown')}\n"
            f"Message: {error.get('message', 'Unknown error')}"
        )

    flight_data = data.get("data", [])

    if not flight_data:

        route_text = ""

        if dep_iata and arr_iata:
            route_text = f" for route {dep_iata} to {arr_iata}"

        elif dep_iata:
            route_text = f" from {dep_iata}"

        elif arr_iata:
            route_text = f" to {arr_iata}"

        return (
            f"No live flight data found{route_text}.\n\n"
            "Note: AviationStack provides live/status flight data, "
            "not ticket prices. For actual fare prices, "
            "use a flight-pricing API such as Amadeus."
        )

    route_info = "Global live flights"

    if dep_iata and arr_iata:
        route_info = f"Live flights from {dep_iata} to {arr_iata}"

    elif dep_iata:
        route_info = f"Live flights from {dep_iata}"

    elif arr_iata:
        route_info = f"Live flights to {arr_iata}"

    formatted_flights = [
        format_flight(flight)
        for flight in flight_data[:limit]
    ]

    return f"{route_info}\n\n" + "\n\n---\n\n".join(formatted_flights)


if __name__ == "__main__":
    print(search_flight("Plan a 7 days japan trip from bangladesh"))
    print("\n" + "=" * 80 + "\n")
    print(search_flight("all country flight info"))



