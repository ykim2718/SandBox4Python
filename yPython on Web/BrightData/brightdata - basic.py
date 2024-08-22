"""
y, 2024.8.21
brightdata - basic.py.py
https://brightdata.com/cp/zones/proxy_examples?id=<BRIGHTDATA_USER>&type=api&zone=korea&example=simple
"""

import sys
import urllib.request
import ssl
import pathlib
import requests

# print('If you get error "ImportError: No module named \'six\'" install six:\n' + \
#       '$ sudo pip install six\n\n')

# Bright Data Access
brd_user = '<BRIGHTDATA_USER>'
brd_zone = 'korea'
brd_passwd = '<BRIGHTDATA_PASSWORD>'
brd_superpoxy = 'brd.superproxy.io:22225'
brd_connectStr = 'brd-customer-' + brd_user + '-zone-' + brd_zone + ':' + brd_passwd + '@' + brd_superpoxy
print(f"{brd_connectStr=}")

# Switch between brd_test_url to get a json instead of txt response:
# brd_test_url = 'https://geo.brdtest.com/mygeo.json'
brd_test_url = 'https://geo.brdtest.com/welcome.txt'

# Load the CA certificate file
# ca_file_path = 'ENTER YOUR CERT FILE HERE'
ca_file_path = str(pathlib.Path(__file__).with_name('ca.crt'))
context = ssl.create_default_context(cafile=ca_file_path)

# sys.version_info: 'sys.version_info(major=3, minor=10, micro=14, releaselevel='final', serial=0)
# sys.version_info[0:3] = [3, 10, 14]
if sys.version_info[0] == 2:
    import six
    from six.moves.urllib import request

    opener = request.build_opener(
        request.ProxyHandler(
            {'http': 'http://' + brd_connectStr,
             'https': 'https://' + brd_connectStr}),
        request.HTTPSHandler(context=context)
    )
    print(opener.open(brd_test_url).read())
elif sys.version_info[0] == 3:
    if True:
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({
                'http': f"http://{brd_connectStr}",
                'https': f"https://{brd_connectStr}",
            }),
            urllib.request.HTTPSHandler(context=context)
        )
        print(opener.open(brd_test_url).read().decode())
    else:
        session = requests.session()
        session.proxies = {
            'http': f"http://{brd_connectStr}",
            'https': f"https://{brd_connectStr}",
        }
        ip_address = session.get('https://checkip.amazonaws.com/', verify=False)
        print(f"{ip_address.text.strip()=}")

