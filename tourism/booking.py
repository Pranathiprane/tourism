from datetime import date
import secrets
from tourism.db import query, execute
from tourism.pricing import calculate_price

def rooms_available(hotel_id, check_in, check_out):
    hotel = query("SELECT total_rooms FROM hotels WHERE hotel_id=%s", (hotel_id,))
    if not hotel: return 0
    booked = query("SELECT COALESCE(SUM(rooms),0) AS used FROM bookings WHERE hotel_id=%s AND status='CONFIRMED' AND check_in < %s AND check_out > %s", (hotel_id, check_out, check_in))[0]["used"]
    return max(0, int(hotel[0]["total_rooms"]) - int(booked))

def create_booking(tourist_id, hotel_id, package_id, check_in, check_out, rooms, guests, discount_percent=0):
    if check_out <= check_in or check_in < date.today(): raise ValueError("Please select valid future travel dates.")
    if rooms < 1 or guests < 1: raise ValueError("Rooms and guests must be at least one.")
    hotel = query("SELECT price_per_night FROM hotels WHERE hotel_id=%s", (hotel_id,))
    if not hotel: raise ValueError("Hotel not found.")
    nights = (check_out-check_in).days
    package_price = 0
    if package_id:
        package = query("SELECT base_price FROM packages WHERE package_id=%s", (package_id,))
        if package: package_price = package[0]["base_price"]
    price = calculate_price(hotel[0]["price_per_night"], nights, rooms, package_price, discount_percent)
    available = rooms_available(hotel_id, check_in, check_out)
    status = "CONFIRMED" if available >= rooms else "WAITLISTED"
    code = f"BK-{date.today().year}-{secrets.randbelow(900000)+100000}"
    booking_id = execute("INSERT INTO bookings(booking_code,tourist_id,hotel_id,package_id,check_in,check_out,rooms,guests,total_amount,status) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (code,tourist_id,hotel_id,package_id or None,check_in,check_out,rooms,guests,price["total"],status))
    if status == "WAITLISTED":
        pos = query("SELECT COALESCE(MAX(queue_position),0)+1 AS p FROM waitlist")[0]["p"]
        execute("INSERT INTO waitlist(booking_id,queue_position) VALUES(%s,%s)", (booking_id,pos))
    return code, status, price

def promote_waitlist(hotel_id=None):
    """Promote oldest eligible waitlist entries when their requested rooms fit."""
    sql = "SELECT w.waitlist_id,w.queue_position,b.* FROM waitlist w JOIN bookings b ON b.booking_id=w.booking_id WHERE b.status='WAITLISTED'"
    params=()
    if hotel_id:
        sql += " AND b.hotel_id=%s"; params=(hotel_id,)
    sql += " ORDER BY w.queue_position ASC"
    promoted=[]
    for row in query(sql,params):
        if rooms_available(row['hotel_id'],row['check_in'],row['check_out']) >= row['rooms']:
            execute("UPDATE bookings SET status='CONFIRMED' WHERE booking_id=%s",(row['booking_id'],))
            execute("DELETE FROM waitlist WHERE waitlist_id=%s",(row['waitlist_id'],))
            promoted.append(row['booking_code'])
    return promoted
