from pandas import read_excel
import icalendar as ical
from tkinter import Tk, filedialog
from datetime import time, datetime
from zoneinfo import ZoneInfo

tz = ZoneInfo("America/New_York")


def parse_start(table_row):
    time = parse_time(table_row[10].split(" | ")[1].split(" - ")[0])
    date = table_row[12].date()
    ret = datetime.combine(date, time, tz)
    return datetime.combine(date, time, tz)


def parse_end(table_row):
    time = parse_time(table_row[10].split(" | ")[1].split(" - ")[1])
    date = table_row[12].date()

    return datetime.combine(date, time, tz)


def parse_rrule(table_row):
    one_to_two = {
        "M": "MO",
        "T": "TU",
        "W": "WE",
        "R": "TH",
        "F": "FR",
        "S": "SA",
        "U": "SU",
    }
    days = [one_to_two[x] for x in table_row[10].split(" | ")[0].split("-")]

    final_date = table_row[13].date()
    date_str = final_date.strftime("%Y%m%dT000000Z")

    return "FREQ=WEEKLY;BYDAY=" + ",".join(days) + ";UNTIL=" + date_str


def parse_time(time_str):  # String like HH:MM AM
    am = "am" in time_str.lower()
    hours, minutes = [int(x) for x in time_str[:-3].split(":")]
    if am and hours == 12:
        hours = 0
    if not am and hours != 12:
        hours += 12

    return time(hours, minutes)


def parse_summary(table_row):
    return table_row[1]


def parse_description(table_row):
    return table_row[6]


def parse_location(table_row):
    return table_row[10].split(" | ")[2]


root = Tk()
root.withdraw()

file_path = filedialog.askopenfilename(
    title="Select a workday xlsx file",
    filetypes=(("Excel files", "*.xlsx"), ("All files", "*.*")),
)

data = read_excel(file_path).to_numpy()

start_row_i = []
for i, row in enumerate(data):
    if row[0] == "My Enrolled Courses":
        start_row_i.append(i + 3)

end_row_i = []
for i, row in enumerate(data):
    if row[0] == "My Dropped/Withdrawn Courses":
        end_row_i.append(i)


def parse_times(cal_row):
    text = cal_row[10]


cal = ical.Calendar()

for start, end in zip(start_row_i, end_row_i):
    class_table = data[start:end]
    for row in class_table:
        e = ical.Event()
        e.start = parse_start(row)
        e.end = parse_end(row)
        e.add("RRULE", parse_rrule(row))
        e.add("SUMMARY", parse_summary(row))
        e.add("DESCRIPTION", parse_description(row))
        e.add("LOCATION", parse_location(row))
        cal.add_component(e)

save_path = filedialog.asksaveasfilename(
    initialfile="class_calender.ics",
    defaultextension=".ics",
    filetypes=[("iCalendar Files", "*.ical")],
)

if save_path:
    with open(save_path, "wb") as file:
        file.write(cal.to_ical())
