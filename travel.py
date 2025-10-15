import requests
import urllib.parse

# URL base para las peticiones
route_url = "https://graphhopper.com/api/1/route?"
key = "0348db0d-3853-42e0-845e-e0bcc373d832"  # Reemplaza con tu API Key válida

def geocoding(location, key):
    while location == "":
        location = input("Ingrese nuevamente la ubicación: ")
    geocode_url = "https://graphhopper.com/api/1/geocode?"
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})
    replydata = requests.get(url)
    json_data = replydata.json()
    json_status = replydata.status_code

    if json_status == 200:
        lat = json_data["hits"][0]["point"]["lat"]
        lng = json_data["hits"][0]["point"]["lng"]
        name = json_data["hits"][0]["name"]
        value = json_data["hits"][0]["osm_value"]

        country = json_data["hits"][0].get("country", "")
        state = json_data["hits"][0].get("state", "")

        if state and country:
            new_loc = f"{name}, {state}, {country}"
        elif country:
            new_loc = f"{name}, {country}"
        else:
            new_loc = name

        print(f"📍 Ubicación encontrada: {new_loc} (Tipo: {value})\nURL API: {url}")
    else:
        lat, lng, new_loc = "null", "null", location
        print(f"❌ Error de geocodificación ({json_status}): {json_data.get('message', '')}")

    return json_status, lat, lng, new_loc


while True:
    print("\n===========================================")
    print("🚗 Perfiles de vehículo disponibles en GraphHopper:")
    print("===========================================")
    print("car → Auto\nbike → Bicicleta\nfoot → A pie")
    print("===========================================")
    profile = ["car", "bike", "foot"]

    vehicle = input("Ingrese un tipo de vehículo (o 's' para salir): ").lower()
    if vehicle in ["quit", "s"]:
        break
    elif vehicle not in profile:
        vehicle = "car"
        print("⚠️ Perfil inválido. Se usará el perfil por defecto: 'car'.")

    loc1 = input("Ingrese el punto de inicio: ")
    if loc1 in ["quit", "q"]:
        break
    orig = geocoding(loc1, key)

    loc2 = input("Ingrese el destino: ")
    if loc2 in ["quit", "q"]:
        break
    dest = geocoding(loc2, key)

    print("===========================================")
    if orig[0] == 200 and dest[0] == 200:
        op = f"&point={orig[1]}%2C{orig[2]}"
        dp = f"&point={dest[1]}%2C{dest[2]}"
        # 👇 agregamos locale=es para obtener instrucciones en español
        params = urllib.parse.urlencode({
            "key": key,
            "vehicle": vehicle,
            "locale": "es",
            "instructions": "true"
        })
        paths_url = route_url + params + op + dp

        response = requests.get(paths_url)
        paths_status = response.status_code
        paths_data = response.json()

        print(f"Estado de la API de Rutas: {paths_status}")
        print(f"URL de consulta: {paths_url}")
        print("===========================================")
        print(f"🗺️ Dirección desde {orig[3]} hasta {dest[3]} en {vehicle}")
        print("===========================================")

        if paths_status == 200:
            km = paths_data["paths"][0]["distance"] / 1000
            miles = km / 1.61
            tiempo_ms = paths_data["paths"][0]["time"]
            sec = int(tiempo_ms / 1000 % 60)
            min = int(tiempo_ms / 1000 / 60 % 60)
            hr = int(tiempo_ms / 1000 / 60 / 60)

            print(f"📏 Distancia total: {km:.1f} km / {miles:.1f} millas")
            print(f"⏱️ Duración del viaje: {hr:02d}:{min:02d}:{sec:02d}")
            print("===========================================")

            # Instrucciones traducidas
            for i, instr in enumerate(paths_data["paths"][0]["instructions"], start=1):
                texto = instr["text"]
                distancia = instr["distance"] / 1000
                print(f"{i}. {texto} ({distancia:.1f} km)")

            print("===========================================")
        else:
            print("❌ Error al generar la ruta:", paths_data.get("message", "Error desconocido"))
    else:
        print("❌ Error al obtener coordenadas. Revise las ubicaciones e intente nuevamente.")