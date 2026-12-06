import re
from datetime import date

def valid_email(value):
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", value.strip()))

def valid_indian_phone(value):
    return bool(re.fullmatch(r"[6-9]\d{9}", value.strip()))

def valid_dates(check_in, check_out):
    return check_in >= date.today() and check_out > check_in

def valid_booking_code(value):
    return bool(re.fullmatch(r"BK-\d{4}-\d{4,}", value.strip()))
