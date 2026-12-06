import numpy as np
import pandas as pd
from tourism.db import query

def booking_frame():
    rows = query("""
        SELECT b.booking_code, b.check_in, b.total_amount, b.status,
               h.destination, h.hotel_name, h.rating
        FROM bookings b JOIN hotels h ON b.hotel_id=h.hotel_id
    """)
    return pd.DataFrame(rows)

def analytics_summary():
    df = booking_frame()
    if df.empty:
        return df, {}
    df["check_in"] = pd.to_datetime(df["check_in"])
    confirmed = df[df["status"] == "CONFIRMED"]
    summary = {
        "total_bookings": len(df),
        "confirmed_bookings": len(confirmed),
        "revenue": float(confirmed["total_amount"].sum()),
        "average_rating": float(np.mean(df["rating"].dropna())) if df["rating"].notna().any() else 0,
        "top_destination": df["destination"].value_counts().index[0]
    }
    return df, summary
