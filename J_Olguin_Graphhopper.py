import requests
import urllib.parse
import sys

route_url = "https://graphhopper.com/api/1/route?"
key = "9f1d2dd6-0eb7-4091-96f2-ccd3c6fed7d4" 

def geocoding(location, key):
    while location == "":
        location = input("Por favor, ingrese la ubicación nuevamente: ")

    geocode_url = "https://graphhopper.com/api/1/geocode?"
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})
    
    try:
        replydata = requests.get(url)
        json_data = replydata.json()
        json_status = replydata.status_code

        if json_status == 200 and len(json_data["hits"]) != 0:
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
            
            print(f"URL API Geocoding para {new_loc} (Tipo: {value})\n{url}")
            
            return json_status, lat, lng, new_loc
        
        else:
            lat = "null"
            lng = "null"
            new_loc = location
            if json_status != 200:
                print(f"Estado API Geocode: {json_status}\nMensaje de error: {json_data.get('message', 'Error desconocido')}")
            else:
                print(f"No se encontraron resultados para: {location}")
            
            return json_status, lat, lng, new_loc

    except requests.exceptions.RequestException as e:
        print(f"Error de conexión: {e}")
        return None, None, None, None

while True:
    print("\n" + "+" * 45)
    print("Perfiles de vehículo disponibles en Graphhopper:")
    print("+" * 45)
    print("Auto (escriba 'car')")
    print("Bicicleta (escriba 'bike')")
    print("A pie (escriba 'foot')")
    print("+" * 45)
    
    profile = ["car", "bike", "foot"]
    
    vehicle = input("Ingrese un perfil de la lista: ")

    if vehicle.lower() == "salir" or vehicle.lower() == "s":
        break
    elif vehicle in profile:
        vehicle = vehicle
    else:
        print("No ingresó un perfil válido. Usando 'car' por defecto.")
        vehicle = "car"

    loc1 = input("Ubicación de Origen: ")
    if loc1.lower() == "salir" or loc1.lower() == "s":
        break
        
    orig = geocoding(loc1, key)
    if orig[0] is None or orig[0] == "exit": break 

    loc2 = input("Ubicación de Destino: ")
    if loc2.lower() == "salir" or loc2.lower() == "s":
        break

    dest = geocoding(loc2, key)
    if dest[0] is None or dest[0] == "exit": break

    print("=" * 60)

    if orig[0] == 200 and dest[0] == 200:
        op = f"&point={orig[1]}%2C{orig[2]}"
        dp = f"&point={dest[1]}%2C{dest[2]}"
        
        params = {
            "key": key, 
            "vehicle": vehicle,
            "locale": "es"
        }
        paths_url = route_url + urllib.parse.urlencode(params) + op + dp
        
        try:
            paths_reply = requests.get(paths_url)
            paths_status = paths_reply.status_code
            paths_data = paths_reply.json()

            print(f"Estado API Routing: {paths_status}\nURL API Routing:\n{paths_url}")
            print("=" * 60)

            if paths_status == 200:
                print(f"Direcciones desde {orig[3]} hasta {dest[3]} en {vehicle}")
                print("=" * 60)

                distance_m = paths_data["paths"][0]["distance"]
                time_ms = paths_data["paths"][0]["time"]
                
                miles = (distance_m / 1000) / 1.60934
                km = distance_m / 1000
                
                total_seconds = time_ms // 1000
                sec = int(total_seconds % 60)
                min = int((total_seconds // 60) % 60)
                hr = int(total_seconds // 3600)

                print(f"Distancia de Viaje: {miles:.2f} millas / {km:.2f} km")
                print(f"Duración de Viaje: {hr:02d}:{min:02d}:{sec:02d}")
                print("-" * 60) 

                for instruccion in paths_data["paths"][0]["instructions"]:
                    path = instruccion["text"]
                    distance = instruccion["distance"]
                    print(f"{path} ({distance/1000:.2f} km / {distance/1000/1.60934:.2f} millas)")
                
                print("=" * 60)

            else:
                print(f"Mensaje de error de ruta: {paths_data.get('message', 'Error al calcular la ruta')}")
                print("*" * 60)
        
        except requests.exceptions.RequestException as e:
            print(f"Error de conexión en API de ruta: {e}")
            
print("\nSaliendo del programa.")