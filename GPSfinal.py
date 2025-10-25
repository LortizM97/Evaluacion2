import requests
import urllib.parse
from googletrans import Translator

route_url = "https://graphhopper.com/api/1/route?"
key = "0a3908eb-0eee-474e-8c88-cc6185d04f43"

traductor = Translator()

def geocoding(location, key):
    while location == "":
        location = input("Ingrese nuevamente la ubicación: ")
    geocode_url = "https://graphhopper.com/api/1/geocode?"
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})
    replydata = requests.get(url)
    json_data = replydata.json()
    json_status = replydata.status_code
    if json_status == 200 and len(json_data["hits"]) != 0:
        lat = json_data["hits"][0]["point"]["lat"]
        lng = json_data["hits"][0]["point"]["lng"]
        name = json_data["hits"][0]["name"]
        state = json_data["hits"][0].get("state", "")
        country = json_data["hits"][0].get("country", "")
        new_loc = f"{name}, {state}, {country}"
    else:
        lat = "null"
        lng = "null"
        new_loc = location
        if json_status != 200:
            print("Error en la API de geocodificación:", json_data.get("message", "Error desconocido."))
    return json_status, lat, lng, new_loc

while True:
    print("\n+++++++++++++++++++++++++++++++++++++++++++++")
    print("Perfiles de vehículo disponibles en Graphhopper:")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    print("auto, bicicleta, pie")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    profile = ["car", "bike", "foot"]
    vehicle = input("Ingrese un modo de transporte de la lista anterior: ").lower()
    if vehicle in ["q", "quit", "s", "salir"]:
        break
    elif vehicle == "auto":
        vehicle = "car"
    elif vehicle == "bicicleta":
        vehicle = "bike"
    elif vehicle == "pie":
        vehicle = "foot"
    elif vehicle not in profile:
        vehicle = "car"
        print("No se ingresó un modo válido. Se usará 'auto' por defecto.")
    loc1 = input("Ubicación de inicio: ")
    if loc1.lower() in ["q", "quit", "s", "salir"]:
        break
    orig = geocoding(loc1, key)
    loc2 = input("Destino: ")
    if loc2.lower() in ["q", "quit", "s", "salir"]:
        break
    dest = geocoding(loc2, key)
    print("=================================================")
    if orig[0] == 200 and dest[0] == 200:
        op = "&point=" + str(orig[1]) + "%2C" + str(orig[2])
        dp = "&point=" + str(dest[1]) + "%2C" + str(dest[2])
        paths_url = route_url + urllib.parse.urlencode({"key": key, "vehicle": vehicle}) + op + dp
        paths_status = requests.get(paths_url).status_code
        paths_data = requests.get(paths_url).json()
        print("Estado de la API de rutas:", paths_status)
        print("URL de la solicitud:\n" + paths_url)
        print("=================================================")
        print(f"Direcciones desde {orig[3]} hasta {dest[3]} en {vehicle}")
        print("=================================================")
        if paths_status == 200:
            km = paths_data["paths"][0]["distance"] / 1000
            miles = km / 1.61
            sec = int(paths_data["paths"][0]["time"] / 1000 % 60)
            minu = int(paths_data["paths"][0]["time"] / 1000 / 60 % 60)
            hr = int(paths_data["paths"][0]["time"] / 1000 / 60 / 60)
            print("Distancia recorrida: {:.2f} millas / {:.2f} km".format(miles, km))
            print("Duración del viaje: {:02d}:{:02d}:{:02d}".format(hr, minu, sec))
            print("=================================================")
            for each in range(len(paths_data["paths"][0]["instructions"])):
                texto = paths_data["paths"][0]["instructions"][each]["text"]
                distancia = paths_data["paths"][0]["instructions"][each]["distance"]
                texto_es = traductor.translate(texto, src='en', dest='es').text
                print("{0} ({1:.2f} km / {2:.2f} millas)".format(texto_es, distancia/1000, distancia/1000/1.61))
            print("=================================================")
        else:
            print("Error:", paths_data.get("message", "No se encontró una ruta válida."))
            print("*************************************************")