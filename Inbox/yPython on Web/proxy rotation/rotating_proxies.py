"""
y, 2024.8.7
get_free_proxies.py
https://www.youtube.com/watch?v=FbtCl9jJyyc
https://free-proxy-list.net/    <<  Free Proxy List
http://ipinfo.io/json
    {
        "ip": "142.118.158.36",
        "hostname": "lnsm3-montreal01-142-118-158-36.internet.virginmobile.ca",
        "city": "Montréal",
        "region": "Quebec",
        "country": "CA",
        "loc": "45.5088,-73.5878",
        "org": "AS577 Bell Canada",
        "postal": "H3H",
        "timezone": "America/Toronto",
        "readme": "https://ipinfo.io/missingauth"
      }
"""


import requests

free_proxies = []
valid_proxies = []


with open('free_proxy_list.txt', 'r') as f:
    proxies = f.read().split('\n')
    for proxy in proxies:
        free_proxies.append(proxy)
print(f"{len(free_proxies)=}")


def check_proxies(proxies, count=10) -> list:
    a = []
    for j, proxy in enumerate(proxies, start=1):
        try:
            r = requests.get('http://ipinfo.io/json', proxies={'http': proxy, 'https': proxy})
        except:
            continue
        if r.status_code == 200:
            # print(proxy)
            a.append(proxy)
            if len(a) == count:
                break
        else:
            print(f"[{j}] {r.status_code=}")
    return a


valid_proxies = check_proxies(free_proxies, count=10)
print(f"{len(valid_proxies)=}")


sites_to_check = [
    'http://books.toscrape.com/',
    'https://api.myip.com/',
    'https://ident.me/',
    'https://api.ipify.org/',
    'https://checkip.amazonaws.com/',
    'https://www.google.com/',
    'https://insight.stockplus.com/',
]

my_public_ip = requests.get('https://api.ipify.org').content.decode('utf8')
print(f"{my_public_ip=}")

for j, site in enumerate(sites_to_check):
    proxy = valid_proxies[j % len(valid_proxies)]
    try:
        print(f"{site} with {proxy=}")
        r = requests.get(site, proxies={'http': proxy, 'https': proxy})  # FIXME
        # r = requests.get(site, proxies={'http': f"http://{proxy}", 'https': f"https://{proxy}"})
        # r = requests.get(site)  # Working
        print(f"\t{r.status_code=}")
        print(f"\t{r.text=}")
    except Exception as e:
        print(f"\tFailed: {e=}")

"""
89.117.130.19:80
219.65.73.81:80
82.102.10.253:80
186.233.239.67:8443
195.23.57.78:80
50.223.239.183:80
50.172.75.127:80
50.168.72.116:80
50.217.226.41:80
50.144.166.226:80
len(valid_proxies)=10
my_public_ip='142.118.158.36'
http://books.toscrape.com/ with proxy='89.117.130.19:80'
	Failed: e=ProxyError(MaxRetryError("HTTPConnectionPool(host='89.117.130.19', port=80): Max retries exceeded with url: http://books.toscrape.com/ (Caused by ProxyError('Unable to connect to proxy', ConnectTimeoutError(<urllib3.connection.HTTPConnection object at 0x0000025C9B3BB070>, 'Connection to 89.117.130.19 timed out. (connect timeout=None)')))"))
https://api.myip.com/ with proxy='89.117.130.19:80'
	Failed: e=ReadTimeout(ReadTimeoutError("HTTPSConnectionPool(host='api.myip.com', port=443): Read timed out. (read timeout=None)"))
https://ident.me/ with proxy='219.65.73.81:80'
	Failed: e=ConnectionError(ProtocolError('Connection aborted.', RemoteDisconnected('Remote end closed connection without response')))
https://api.ipify.org/ with proxy='82.102.10.253:80'
	Failed
https://checkip.amazonaws.com/ with proxy='186.233.239.67:8443'
	Failed
https://www.google.com/ with proxy='195.23.57.78:80'
	Failed
https://insight.stockplus.com/ with proxy='50.223.239.183:80'
	Failed
"""
