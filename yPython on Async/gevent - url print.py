"""
y, gevent - url print.py, 2017.7.26

https://mingrammer.com/translation-asynchronous-python

"""

import gevent

gevent.monkey.patch_all()
urls = ['http://www.google.com', 'http://www.yandex.ru', 'http://www.python.org']

def print_head(url):
    print('Starting {}'.format(url))
    data = urlopen(url).read()
    print('{}: {} bytes: {}'.format(url, len(data), data))

jobs = [genvent.spawn(print_head, _url) for _url in urls]

gevent.wait(jobs)