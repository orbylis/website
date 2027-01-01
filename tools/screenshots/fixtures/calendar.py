#!/usr/bin/env python3
"""Print a fictional month of events (the current month) as an iCalendar file, for the Calendar screenshot.

Install in the VM as ~/.local/share/evolution/calendar/system/calendar.ics and restart evolution-calendar-factory.
"""
import datetime as dt

TODAY = dt.date.today()
MONTH = TODAY.strftime("%Y%m")
DAYS = ((TODAY.replace(day=28) + dt.timedelta(4)).replace(day=1) - dt.timedelta(1)).day

WEEKLY = [("Team stand-up", (0, 1, 2, 3, 4), 9, "Video call"), ("Gym", (0, 2), 18, "Fitness Hub"),
          ("Yoga class", (5,), 8, "Studio 4")]
SINGLE = [(7, 11, "Design review"), (8, 19, "Jordan's birthday dinner"), (9, 17, "Book flights"),
          (10, 14, "Quarterly planning"), (11, 20, "Movie night"), (12, 11, "Hike at the lake"),
          (15, 19, "Book club"), (17, 18, "Family video call"), (18, 17, "Team lunch"),
          (24, 10, "Trip to the coast"), (28, 21, "Dinner with friends")]


def event(number, day, hour, title, place=""):
    start = f"{MONTH}{day:02d}T{hour:02d}0000"
    lines = ["BEGIN:VEVENT", f"UID:shot-{number}@example.com", f"DTSTAMP:{MONTH}01T000000Z", f"DTSTART:{start}",
             f"DTEND:{MONTH}{day:02d}T{hour:02d}3000", f"SUMMARY:{title}"]
    return lines + ([f"LOCATION:{place}"] if place else []) + ["END:VEVENT"]


events = [(day, hour, title, place) for day in range(1, DAYS + 1) for title, days, hour, place in WEEKLY
          if dt.date(TODAY.year, TODAY.month, day).weekday() in days]
events += [(day, hour, title, "") for day, hour, title in SINGLE]
lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//orbylis-desktop//screenshots//EN"]
for number, item in enumerate(events):
    lines += event(number, *item)
print("\r\n".join(lines + ["END:VCALENDAR"]))
