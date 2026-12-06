def calculate_price(room_rate, nights, rooms, package_price=0, discount_percent=0):
    subtotal = float(room_rate) * nights * rooms + float(package_price)
    discount = subtotal * min(max(discount_percent, 0), 20) / 100
    taxable = subtotal - discount
    service_fee = taxable * 0.02
    gst = taxable * 0.05
    return {
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "service_fee": round(service_fee, 2),
        "gst": round(gst, 2),
        "total": round(taxable + service_fee + gst, 2)
    }
