import pandas as pd
import time
import requests
from random import randint
from datetime import datetime
from time import sleep, strftime, localtime, mktime, strptime
from csv import DictWriter, DictReader

VK_VERSION = '5.92'
VK_ACCESS_TOKEN = '9357b88ab35366b3169006e89d76d88eaa7ef14feab790c230c724f57dc8aed4fbe4666abbf6869077c09'

omsk = (54.971684, 73.372649) # Ленинградский мост (географический центр)
dist = 3000 #радиус
maxTS = 1546387200 # 00:00 30.01.2019
minTS = 1546300800 # 00:00 28.02.2019

def getVK(geo, minTimestamp, maxTimestamp, offset):
    params = {
        'lat': geo[0],
        'long': geo[1],
        'count': '1000',
        'offset': offset,
        'radius': dist,
        'start_time': minTimestamp,
        'end_time': maxTimestamp,
        'access_token': VK_ACCESS_TOKEN,
        'v': VK_VERSION,
        'sort': 0   # по дате создания
    }
    return requests.get("https://api.vk.com/method/photos.search",
    params=params, verify=True).json()

# resp = getVK(geo[0], geo[1], dist, minTS, maxTS, 0) # 'count': 411874, max_count = 1000

def save_to_csv(data, path):
    with open(path, 'w', newline='', encoding='utf-8') as csvfile:
        columns = list(data[0].keys())
        columns.sort()
        writer = DictWriter(csvfile, fieldnames=columns, delimiter=';')
        writer.writeheader()
        writer.writerows(data)

def save_map_to_csv(map_data, path):
    with open(path, 'w', newline='', encoding='utf-8') as csvfile:
        columns = ['id', 'date', 'lat', 'long']
        writer = DictWriter(csvfile, fieldnames=columns, delimiter=';')
        writer.writeheader()
        for key in map_data:
            data = {
                'id': key[0],
                'date': time.strftime("%d.%m.%Y", time.localtime(key[1])),
                'lat': map_data[key][0],
                'long': map_data[key][1],
            }
            writer.writerow(data)

# resp = getVK(geo[0], geo[1], dist, minTS, maxTS, 826)

# len(resp['response']['items'])

def save_map_to_csv(map_data, path):
    with open(path, 'w', newline='', encoding='utf-8') as csvfile:
        columns = ['id', 'date', 'lat', 'long']
        writer = DictWriter(csvfile, fieldnames=columns, delimiter=';')
        writer.writeheader()
        for key in map_data:
            data = {
                'id': key[0],
                'date': strftime("%d.%m.%Y", localtime(key[1])),
                'lat': map_data[key][0],
                'long': map_data[key][1],
            }
            writer.writerow(data)

def read_csv_to_map(map_data, path):
    with open(path, newline='', encoding='utf-8') as csvfile:
        reader = DictReader(csvfile, delimiter=';')
        for row in reader:
            map_data[(int(row['id']),
                      int(mktime(strptime(row['date'], '%d.%m.%Y'))))] = (float(row['lat']), float(row['long']))

# parsing the server response into map_data[]
def save_to_map(resp):
    try:
        items = resp['response']['items']
    except KeyError:
        return
    for f in items:
        try:
            map_data[(f['id'], f['date'])] = (f['lat'], f['long'])
        except KeyError:
            continue

def save_to_list(resp, data, geotags):
    for f in resp['response']['items']:
        data.append({
            'lat': f['lat'], 
            'long': f['long'], 
            'date': f['date'], 
            'id': f['id']
        })
        geotags.append((f['lat'], f['long']))

map_data = {}
step = 24*60*60 # шаг - 1 день
i = minTS
geo = omsk
while i < maxTS:
    resp = getVK(geo, i, i+step, 0)
#     save_to_list(resp, data, evpphotos)f
    save_to_map(resp)
    count = resp['response']['count']
    returned = len(resp['response']['items'])
    print ('{}: count {} ret {}'.format(time.strftime("%d.%m.%Y", time.localtime(i)), count, returned))
    if count > returned:
        offset = returned
        while offset < count and offset < 3000:
            resp = getVK(geo, i, i+step, offset)
#             save_to_list(resp, data, evpphotos)
            save_to_map(resp)
            count = resp['response']['count']
            returned = len(resp['response']['items'])
#             print ('{}: count {} ret {} off {}'.format(time.strftime("%d.%m.%Y", time.localtime(i)), count, returned, offset))
            offset = offset + returned
            if returned == 0:
                break
    i = i + step
    sleep(0.5)      


save_map_to_csv(map_data, 'omsk.csv')