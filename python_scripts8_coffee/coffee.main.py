import json
import folium
import requests
import webbrowser
import os
from dotenv import load_dotenv
from geopy import distance


def fetch_coordinates(apikey, address):
    base_url = "https://geocode-maps.yandex.ru/1.x"
    response = requests.get(base_url, params={
        "geocode": address,
        "apikey": apikey,
        "format": "json",
    })
    response.raise_for_status()
    found_places = response.json()['response']['GeoObjectCollection']['featureMember']

    if not found_places:
        return None

    most_relevant = found_places[0]
    lon, lat = most_relevant['GeoObject']['Point']['pos'].split(" ")
    return lat, lon


def get_cafe_distanse(cafe):
    return cafe['distanse']


def main():
    load_dotenv()
    api_key = os.getenv('API_KEY')
    with open("coffee.json", "r", encoding="CP1251") as my_file:
        file_contents = my_file.read()
        coffee_addresses = json.loads(file_contents)
    coords_a = fetch_coordinates(api_key, input('Введите ваше местоположение: '))
    coffee = []
    for cafe in coffee_addresses:
        latit = cafe.get("Latitude_WGS84")
        longit = cafe.get("Longitude_WGS84")
        name = cafe.get("Name")
        coords_b = (latit, longit)

        dist = distance.distance(coords_a, coords_b).km
        cafe_coords = {
            'title': name,
            'distanse': dist,
            'latitude': latit,
            'longitude': longit,

        }

        coffee.append(cafe_coords)
    coffee_sorted = sorted(coffee, key=get_cafe_distanse)
    nearest_five_cafe = coffee_sorted[:5]
    m = folium.Map(location=coords_a)
    folium.Marker(
        location=coords_a,
        tooltip="Вы здесь",
        popup=coords_a,
        icon=folium.Icon(color="red", icon="info-sign")
    ).add_to(m)
    for five_cafe in nearest_five_cafe:
        folium.Marker(
            location=[five_cafe['latitude'], five_cafe['longitude']],
            tooltip=five_cafe['title'],
            popup=five_cafe['title'],
            icon=folium.Icon(icon="cloud"),
        ).add_to(m)
    m.save("index.html")
    webbrowser.open("index.html")


if __name__ == '__main__':
    main()
