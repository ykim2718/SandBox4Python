"""
y, threading - call repeatedly.py, 2016.5.18
http://stackoverflow.com/questions/3393612/run-certain-code-every-n-seconds
"""

# from threading import Event, Thread
import threading


def call_repeatedly(interval, func, *args):
    t_event = threading.Event()

    def loop():
        while not t_event.wait(interval):  # the first call is in `interval` secs
            func(*args)

    threading.Thread(target=loop).start()
    return t_event.set


cancel_future_calls = call_repeatedly(1, print, "Hello, World")

# do something else here...
import time

time.sleep(10)

cancel_future_calls()  # stop future calls
