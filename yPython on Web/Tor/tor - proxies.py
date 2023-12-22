"""
y, 2023.12.22
tor - proxies.py
https://stackoverflow.com/questions/30286293/make-requests-using-python-over-tor
    >> tor --service install
    >> tor --service remove
    >> tor --service install -options ControlPort 9051
    >> sc delete Tor Win32 Service
https://manpages.debian.org/experimental/tor/tor.1.en.html
https://2019.www.torproject.org/docs/tor-manual.html.en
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
print(f"{requests.get('https://ident.me', proxies=proxies).text=}")  # '192.42.116.186' << new ip

