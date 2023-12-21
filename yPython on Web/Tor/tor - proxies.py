"""
y, 2023.12.22
"""

from fake_useragent import UserAgent
import requests

url = 'http://data.krx.co.kr/contents/MDC/MAIN/main/index.cmd'
proxies = {
    'http': 'socks5://127.0.0.1:9050',
    'https': 'socks5://127.0.0.1:9050'
}
headers = {'User-Agent': UserAgent().random}
r = requests.get(url, proxies=proxies, headers=headers)
print(f"{r.status_code=}")
print(f"{r.reason=}")
print(f"{requests.get('https://ident.me').text=}")  # '118.220.52.143'
print(f"{requests.get('https://ident.me', proxies=proxies).text=}")  # '192.42.116.186'  < new ip
