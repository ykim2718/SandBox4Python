"""
y, 2016.7.1 - 8.10, requests - sk developer.py

https://developers.sktelecom.com/login/
https://developers.sktelecom.com/projects/project_16745643/services/EventDay/Console/
"""
import requests
import json

url = 'https://apis.sktelecom.com/v1/eventday/days?month={month}&year={year}&day={day}&type=h'
# url = 'https://apis.sktelecom.com/v1/eventday/days?month={12}&year={2016}&day={25}&type=h'
headers = {
    'TDCProjectKey': '<SK_TDC_PROJECT_KEY>'  # ,
    # 'Accept': 'application/json',
    # 'Date': 'Sun, 03 Jul 2016 04:17:19 GMT',
    # 'Host': 'apis.sktelecom.com',
}
params = {
    'year': '2016',
    'month': '12',
    'day': '25'
}

r = requests.get(url, headers=headers, params=params)
print(type(r), r, r.status_code == requests.codes.ok)
print(r.url)
# print(r.text)
# print(r.json)
json = json.loads(r.text)
print(json, type(json))
