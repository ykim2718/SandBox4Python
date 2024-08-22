"""
y, 2024.8.21 - 22
brightdata - basic.py.py
https://brightdata.com/cp/zones/proxy_examples?id=<BRIGHTDATA_USER>&type=api&zone=korea&example=simple
https://docs.brightdata.com/general/account/ssl-certificate
https://brightdata.com/faqs/python-requests/fix-sslerror
"""

import sys
import urllib.request
import ssl
import pathlib
import requests

# https://docs.brightdata.com/general/account/ssl-certificate
# Make sure you add these two line to ignore ssl error
# import ssl
# ssl._create_default_https_context = ssl._create_unverified_context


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
# certificate_file_path = 'ENTER YOUR CERT FILE HERE'
certificate_file_path = pathlib.Path(__file__).with_name('ca.crt')
assert certificate_file_path.exists
context = ssl.create_default_context(cafile=str(certificate_file_path))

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
    if False:
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({
                'http': f"http://{brd_connectStr}",
                'https': f"https://{brd_connectStr}",
            }),
            urllib.request.HTTPSHandler(context=context)
        )
        print(opener.open(brd_test_url).read().decode())
        ip_address = opener.open('https://checkip.amazonaws.com/').read().decode().strip()
        print(f"{ip_address=}")
    else:
        session = requests.session()
        session.proxies = {
            'http': f"http://{brd_connectStr}",
            'https': f"https://{brd_connectStr}",
        }
        if False:
            # Suppress InsecureRequestWarning: Unverified HTTPS request is being made to host 'brd.superproxy.io'
            # https://stackoverflow.com/questions/16903528/how-to-get-response-ssl-certificate-from-requests-in-python
            # Working, 2024.8.22
            from requests.packages.urllib3.exceptions import InsecureRequestWarning
            requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
            ip_address = session.get('https://checkip.amazonaws.com/', verify=False).text.strip()
        else:
            # TODO 2024.8.21, How to use certificate file
            # FIXME 2024.8.22, requests.exceptions.SSLError: HTTPSConnectionPool(host='api.ipify.org', port=443): Max retries exceeded with url
            # https://brightdata.com/faqs/python-requests/fix-sslerror
            # ip_address = session.get('https://api.ipify.org/', cert=str(certificate_file_path)).text.strip()
            ip_address = session.get('https://api.ipify.org/', verify=str(certificate_file_path)).text.strip()
        print(f"{ip_address=}")

