"""
y, 2020.10.29
win32evtlog - basic.py
https://pydole.tistory.com/entry/Python-윈도우-당일-로그-이벤트-로그-파싱
"""

import win32evtlog as wevt
import datetime

today = datetime.datetime.now().date()
day_ago = today - datetime.timedelta(days=1)

# server = 'localhost'  <<< NOT WORKING
server = '127.0.0.1'
logtype = 'Application'
hand = wevt.OpenEventLog(server, logtype)
flags = wevt.EVENTLOG_BACKWARDS_READ | wevt.EVENTLOG_SEQUENTIAL_READ
total = wevt.GetNumberOfEventLogRecords(hand)

while True:
    events = wevt.ReadEventLog(hand, flags, 0)
    if events:
        for evt in events:
            if str(evt.TimeGenerated)[:10] == str(today):
                print('Event Category:', evt.EventCategory)
                print('Time Generated:', evt.TimeGenerated)
                print('Source Name:', evt.SourceName)
                print('Event ID:', evt.EventID)
                print('Event Type:', evt.EventType)
                data = evt.StringInserts

                if data:
                    print('Event Data:')

                    for msg in data:
                        print(msg)

                print('*' * 100)

            elif str(evt.TimeGenerated)[:10] == str(day_ago):
                break
