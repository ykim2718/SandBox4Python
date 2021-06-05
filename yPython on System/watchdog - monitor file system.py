"""
y, watchdog - monitor file system.py, 2017.7.25, 8.8
https://pypi.python.org/pypi/watchdog
"""

import os
import sys
import time
import logging
from watchdog.observers import Observer
from watchdog.events import LoggingEventHandler, FileSystemEventHandler, PatternMatchingEventHandler


class YEventHandler(FileSystemEventHandler):

    def on_modified(self, event):
        print('>>>>', event, event.event_type, time.ctime())

if __name__ == "__main__":

    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(message)s',
                        datefmt='%Y-%m-%d %H:%M:%S')
    path = r'd:\Wolf\Homo academicus\yData of Finance\yFImprove-debug'
    path = r'd:\HA\yData of Finance\yFImprove - debug'
    assert os.path.isdir(path)

    log_event_handler = LoggingEventHandler()
    y_event_handler = YEventHandler()
    observer = Observer()
    observer.schedule(log_event_handler, path, recursive=False)
    observer.schedule(y_event_handler, path, recursive=False)

    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()