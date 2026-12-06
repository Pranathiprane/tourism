import streamlit as st
import pandas as pd
from datetime import date, timedelta
from tourism.db import query, execute
from tourism.validators import valid_email, valid_indian_phone, valid_dates
from tourism.booking import create_booking, rooms_available, promote_waitlist
from tourism.analytics import analytics_summary
from tourism.review_analysis import analyse_reviews
from tourism.db import test_connection
from tourism.scraper import scrape_permitted_page
from tourism.online_search import search_travel

st.set_page_config(page_title="Tourism Intelligence", page_icon="🌍", layout="wide")
with open("assets/style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )
try:
    db_info = test_connection()
    st.sidebar.success("Supabase connected")
except Exception as connection_error:
    st.sidebar.error("Supabase not connected")
    st.sidebar.caption(str(connection_error))
pages = ["Home", "Register Tourist", "Manage Hotels", "Travel Packages",
         "Book a Hotel", "Bookings & Waitlist", "Reviews", "Explore Online", "Website Intelligence", "Analytics & Reports"]
page = st.sidebar.selectbox("Navigate", pages)

def safe_query(sql, params=None):
    try:
        return query(sql, params)
    except Exception as e:
        st.error(f"Database error: {e}")
        return []
if page == "Home":

    # HERO SECTION
    st.markdown("""
    <div style="
        background-image: linear-gradient(
            rgba(15,30,24,0.35),
            rgba(15,30,24,0.55)
        ),
        url('https://images.unsplash.com/photo-1470770841072-f978cf4d019e');
        background-size: cover;
        background-position: center;
        height: 420px;
        border-radius: 18px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 45px;
        margin-bottom: 35px;
    ">
        <p style="color:#ffffff; letter-spacing:4px;">
            DISCOVER YOUR NEXT ADVENTURE
        </p>
        <h1 style="
            color:white;
            font-size:52px;
            font-family:Georgia;
        ">
            Explore Beyond<br>Boundaries.
        </h1>
        <p style="color:white; font-size:18px;">
            Beaches, mountains, nature and unforgettable journeys.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # INTRODUCTION
    st.markdown("""
    <div style="text-align:center; padding:15px;">
        <p style="color:#879681; letter-spacing:3px;">
            TRAVEL • EXPLORE • EXPERIENCE
        </p>
        <h2 style="color:#34483d;">
            Discover Beautiful Places
        </h2>
        <p style="color:#777;">
            Find inspiration for your next memorable journey.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # DESTINATION CATEGORIES
    destinations = [
        ("Mountains", "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b"),
        ("Beaches", "https://images.unsplash.com/photo-1507525428034-b723cf961d3e"),
        ("Waterfalls", "https://images.unsplash.com/photo-1432405972618-c60b0225b8f9"),
        ("Heritage", "https://images.unsplash.com/photo-1564507592333-c60657eea523")
    ]

    cols = st.columns(4)

    for col, (name, image) in zip(cols, destinations):
        with col:
            st.image(image, use_container_width=True)
            st.markdown(
                f"<h4 style='text-align:center;color:#34483d;'>{name}</h4>",
                unsafe_allow_html=True
            )

    st.markdown("---")

  
    # FEATURED HOTELS
    st.markdown("---")
    st.markdown("## Featured Stays")

    hotels = safe_query("""
        SELECT hotel_name, destination, price_per_night, rating
        FROM hotels
        ORDER BY rating DESC
    """)

    if hotels:
        cols = st.columns(2)

        for i, hotel in enumerate(hotels[:4]):
            with cols[i % 2]:
                st.markdown(f"""
                <div style="
                    background:white;
                    padding:25px;
                    border-radius:15px;
                    border:1px solid #e5e5df;
                    margin-bottom:15px;
                ">
                    <p style="color:#879681;letter-spacing:2px;">
                        FEATURED HOTEL
                    </p>
                    <h3 style="color:#34483d;">
                        {hotel['hotel_name']}
                    </h3>
                    <p style="color:#777;">
                        {hotel['destination']}
                    </p>
                    <h3 style="color:#687e5e;">
                        ₹{hotel['price_per_night']} / night
                    </h3>
                    <p style="color:#b18b48;">
                        ★ {hotel['rating']} Rating
                    </p>
                </div>
                """, unsafe_allow_html=True)

    else:
        st.info("No hotels available yet.")

    st.markdown("""
    <div style="
        background:#e9eee5;
        padding:22px;
        border-radius:12px;
        text-align:center;
        margin-top:15px;
    ">
        <h3 style="color:#34483d;">Your journey starts here.</h3>
        <p style="color:#687568;">
            Explore destinations, discover stays and create beautiful memories.
        </p>
    </div>
    """, unsafe_allow_html=True)
elif page == "Register Tourist":

    st.subheader("Tourist Registration")
    st.write("Register your details to start your journey.")

    with st.form("tourist_form"):
        name = st.text_input("Full name")
        email = st.text_input("Email")
        phone = st.text_input("10-digit Indian mobile number")

        submitted = st.form_submit_button(
    "Register",
    type="primary",
    use_container_width=True
)

    if submitted:
        if not name.strip() or not valid_email(email) or not valid_indian_phone(phone):
            st.error("Enter a name, valid email and valid 10-digit Indian mobile number.")
        else:
            try:
                execute(
                    "INSERT INTO tourists(full_name,email,phone) VALUES(%s,%s,%s)",
                    (name.strip(), email.strip(), phone.strip())
                )
                st.success("Tourist registered successfully.")
            except Exception as e:
                st.error(f"Could not register: {e}")

    st.subheader("Registered Tourists")

    tourists = safe_query(
        "SELECT tourist_id,full_name,email,phone FROM tourists"
    )

    st.dataframe(pd.DataFrame(tourists), use_container_width=True)   

elif page == "Manage Hotels":
    st.subheader("Hotel Management")
    with st.form("hotel_form"):
        name = st.text_input("Hotel name")
        destination = st.text_input("Destination")
        address = st.text_input("Address")
        rate = st.number_input("Price per night (₹)", min_value=1.0, value=1500.0)
        rooms = st.number_input("Total rooms", min_value=1, value=10)
        rating = st.slider("Rating", 0.0, 5.0, 4.0, 0.1)
        facilities = st.text_input("Facilities (comma separated)", "WiFi, Breakfast, Parking")
        submitted = st.form_submit_button(
    "Add Hotel",
    type="primary",
    use_container_width=True
)
    if submitted:
        if name.strip() and destination.strip():
            try:
                execute("INSERT INTO hotels(hotel_name,destination,address,price_per_night,total_rooms,rating,facilities) VALUES(%s,%s,%s,%s,%s,%s,%s)",
                        (name,destination,address,rate,rooms,rating,facilities))
                st.success("Hotel added.")
            except Exception as e: st.error(str(e))
        else: st.warning("Hotel name and destination are required.")
    st.dataframe(pd.DataFrame(safe_query("SELECT * FROM hotels")), use_container_width=True)

elif page == "Travel Packages":
    st.subheader("Travel Package Management")
    with st.form("package_form"):
        name = st.text_input("Package name")
        destination = st.text_input("Destination")
        days = st.number_input("Duration (days)", min_value=1, value=3)
        price = st.number_input("Base price (₹)", min_value=1.0, value=5000.0)
        desc = st.text_area("Description")
        submitted = st.form_submit_button(
    "Add Package",
    type="primary",
    use_container_width=True
)
    if submitted:
        if name.strip() and destination.strip():
            try:
                execute("INSERT INTO packages(package_name,destination,duration_days,base_price,description) VALUES(%s,%s,%s,%s,%s)",(name,destination,days,price,desc))
                st.success("Package added.")
            except Exception as e: st.error(str(e))
        else: st.warning("Package name and destination are required.")
    st.dataframe(pd.DataFrame(safe_query("SELECT * FROM packages")), use_container_width=True)

elif page == "Book a Hotel":
    st.subheader("Hotel Booking")

    # Booking page styles
    st.markdown("""
    <style>
    [data-testid="stSlider"] label {
        color: #183d2b !important;
        font-weight: 700 !important;
        font-size: 17px !important;
    }

    [data-testid="stSlider"] p {
        color: #183d2b !important;
        font-weight: 700 !important;
    }

    div[data-testid="stFormSubmitButton"] button {
        background-color: #167a45 !important;
        color: white !important;
        font-weight: 700 !important;
        font-size: 17px !important;
        border-radius: 10px !important;
        min-height: 48px !important;
        width: 100% !important;
        border: none !important;
    }

    div[data-testid="stFormSubmitButton"] button:hover {
        background-color: #105c34 !important;
        color: white !important;
    }
    </style>
    """, unsafe_allow_html=True)

    tourists = safe_query(
        "SELECT tourist_id,full_name,email FROM tourists ORDER BY full_name"
    )

    hotels = safe_query(
        "SELECT hotel_id,hotel_name,destination,price_per_night,total_rooms FROM hotels ORDER BY hotel_name"
    )

    packages = safe_query(
        "SELECT package_id,package_name,destination FROM packages ORDER BY package_name"
    )

    if not tourists or not hotels:
        st.warning("Register at least one tourist and add at least one hotel first.")

    else:
        tmap = {
            t["full_name"]: t
            for t in tourists
        }

        hmap = {
            h["hotel_name"]: h
            for h in hotels
        }
        pmap = {"No package": None}
        pmap.update({
            p["package_name"]: p["package_id"]
            for p in packages
        })

        with st.form("booking_form"):

            tourist_label = st.selectbox("Select Tourist", list(tmap))

            hotel_label = st.selectbox("Select Hotel", list(hmap))

            package_label = st.selectbox(
                "Select Package (Optional)",
                list(pmap)
            )

            ci = st.date_input(
                "Check-in",
                value=date.today() + timedelta(days=1),
                min_value=date.today()
            )

            co = st.date_input(
                "Check-out",
                value=date.today() + timedelta(days=3),
                min_value=date.today() + timedelta(days=1)
            )

            rooms = st.number_input(
                "Number of Rooms",
                min_value=1,
                max_value=20,
                value=1
            )

            guests = st.number_input(
                "Number of Guests",
                min_value=1,
                max_value=40,
                value=2
            )

            st.markdown("### Discount")

            discount = st.slider(
                "Discount (%)",
                min_value=0,
                max_value=20,
                value=0,
                key="booking_discount"
            )

            submitted = st.form_submit_button(
                "Create Booking",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not valid_dates(ci, co):
                st.error(
                    "Check-out must be after check-in and dates must be in the future."
                )

            else:
                try:
                    h = hmap[hotel_label]

                    code, status, price = create_booking(
                        tmap[tourist_label]["tourist_id"],
                        h["hotel_id"],
                        pmap[package_label],
                        ci,
                        co,
                        rooms,
                        guests,
                        discount
                    )

                    st.success(f"Booking {code}: {status}")

                    st.write("### Booking Price Details")
                    st.write(price)

                except Exception as e:
                    st.error(f"Booking failed: {e}")

elif page == "Bookings & Waitlist":
    st.subheader("Bookings and Waiting Queue")
    data = safe_query("""SELECT b.booking_code,t.full_name,h.hotel_name,h.destination,b.check_in,b.check_out,b.rooms,b.total_amount,b.status
                         FROM bookings b JOIN tourists t ON b.tourist_id=t.tourist_id JOIN hotels h ON b.hotel_id=h.hotel_id
                         ORDER BY b.created_at DESC""")
    st.dataframe(pd.DataFrame(data), use_container_width=True)
    waiting = safe_query("""SELECT w.queue_position,b.booking_code,h.hotel_name,b.check_in,b.check_out,b.rooms
                            FROM waitlist w JOIN bookings b ON w.booking_id=b.booking_id
                            JOIN hotels h ON b.hotel_id=h.hotel_id ORDER BY w.queue_position""")
    st.subheader("Waitlist (first come, first served)")
    st.dataframe(pd.DataFrame(waiting), use_container_width=True)
    code = st.text_input("Booking code to cancel")
    if st.button("Cancel booking"):
        try:
            result = query("SELECT booking_id FROM bookings WHERE booking_code=%s AND status IN ('CONFIRMED','WAITLISTED')",(code.strip(),))
            if not result: st.warning("Active booking code not found.")
            else:
                execute("UPDATE bookings SET status='CANCELLED' WHERE booking_id=%s",(result[0]["booking_id"],))
                execute("DELETE FROM waitlist WHERE booking_id=%s",(result[0]["booking_id"],))
                promoted = promote_waitlist()
                st.success("Booking cancelled. " + (f"Promoted: {', '.join(promoted)}" if promoted else "No waitlisted booking currently fits available rooms."))
        except Exception as e: st.error(str(e))

elif page == "Reviews":
    st.subheader("Customer Reviews")
    hotels = safe_query("SELECT hotel_id,hotel_name FROM hotels ORDER BY hotel_name")
    if hotels:
        hmap = {h["hotel_name"]:h["hotel_id"] for h in hotels}
        with st.form("review_form"):
            hotel = st.selectbox("Hotel",list(hmap))
            reviewer = st.text_input("Your name")
            rating = st.slider("Rating",1,5,4)
            review = st.text_area("Write your review")
            submitted = st.form_submit_button("Submit review")
        if submitted:
            if review.strip():
                try:
                    execute("INSERT INTO reviews(hotel_id,tourist_name,rating,review_text) VALUES(%s,%s,%s,%s)",(hmap[hotel],reviewer,rating,review))
                    st.success("Review submitted.")
                except Exception as e: st.error(str(e))
            else: st.warning("Please enter a review.")
        st.dataframe(pd.DataFrame(safe_query("""SELECT r.tourist_name,h.hotel_name,r.rating,r.review_text,r.created_at
                                                 FROM reviews r JOIN hotels h ON r.hotel_id=h.hotel_id ORDER BY r.created_at DESC""")),use_container_width=True)
        if st.button("Analyse review keywords"):
            try:
                for group, counts in analyse_reviews().items():
                    st.write(f"**{group}**", dict(counts))
            except Exception as e: st.error(str(e))
    else: st.info("Add a hotel before submitting reviews.")

elif page == "Explore Online":
    st.subheader("Explore Hotels & Destinations Online")
    st.caption("Search public web information without entering a website URL. Results are informational; verify details with the provider before booking.")

    st.markdown("""
    <style>
    div[data-testid="stTextInput"] input {
        color: #183d2b !important;
        background-color: white !important;
    }
    div[data-testid="stTextInput"] input::placeholder {
        color: #666666 !important;
        opacity: 1 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    with st.form("online_travel_search"):
        search_term = st.text_input(
            "Where do you want to explore?",
            placeholder="e.g. Goa, Manali, Hyderabad",
            key="explore_location"
        )

        category = st.selectbox(
            "What are you looking for?",
            ["All travel results", "Hotels", "Tourist attractions"]
        )

        submitted_search = st.form_submit_button(
            "Search online",
            type="primary"
        )

    if submitted_search:
        if not search_term.strip():
            st.warning("Enter a destination or hotel search term.")
        else:
            with st.spinner("Searching the web for travel information..."):
                try:
                    st.session_state["travel_search_data"] = search_travel(search_term, category)
                    st.session_state["travel_search_term"] = search_term.strip()
                except Exception as e:
                    st.error(str(e))

    data = st.session_state.get("travel_search_data")
    if data:
        if data.get("answer"):
            st.info(data["answer"])
        images = data.get("images", [])
        if images:
            st.markdown("#### Destination photos")
            image_cols = st.columns(min(3, len(images)))
            for idx, image_url in enumerate(images[:3]):
                with image_cols[idx]:
                    st.image(image_url, use_container_width=True)

        st.markdown("#### Search results")
        results = data.get("results", [])
        if not results:
            st.info("No results found. Try another search term.")
        for idx, item in enumerate(results):
            title = item.get("title") or "Travel result"
            url = item.get("url", "")
            content = item.get("content", "")
            with st.container(border=True):
                st.markdown(f"**{title}**")
                if content:
                    st.write(content)
                if url:
                    st.markdown(f"[Open source page]({url})")
                save_label = "Save to my Supabase collection"
                if st.button(save_label, key=f"save_discovery_{idx}_{abs(hash(url or title))}"):
                    try:
                        execute(
                            """INSERT INTO saved_discoveries
                               (search_term, category, title, description, source_url, source_name)
                               VALUES (%s,%s,%s,%s,%s,%s)
                               ON CONFLICT (source_url) DO NOTHING""",
                            (st.session_state.get("travel_search_term", ""), category, title,
                             content, url or None, item.get("source", ""))
                        )
                        st.success("Saved to Supabase collection.")
                    except Exception as e:
                        st.error(f"Could not save. Check that the saved_discoveries SQL table has been created: {e}")

    st.markdown("---")
    st.markdown("#### My saved discoveries")
    try:
        saved = safe_query("SELECT discovery_id, search_term, category, title, source_url, saved_at FROM saved_discoveries ORDER BY saved_at DESC LIMIT 100")
        if saved:
            st.dataframe(pd.DataFrame(saved), use_container_width=True, hide_index=True)
        else:
            st.caption("No saved online discoveries yet.")
    except Exception:
        st.caption("Run the Explore Online SQL migration in Supabase to enable saving results.")

elif page == "Website Intelligence":
    st.subheader("Destination & Hotel Website Intelligence")
    st.caption("Extracts page title, headings and links only from pages whose robots.txt permits this bot. Respect each site's terms and rate limits.")
    st.markdown("""
<style>
div[data-testid="stTextInput"] input {
    color: #183d2b !important;
    background-color: #ffffff !important;
    border: 1px solid #198754 !important;
}

div[data-testid="stTextInput"] input::placeholder {
    color: #777777 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)
    target_url = st.text_input("Permitted public webpage URL", placeholder="https://example.com/travel")
    if st.button("Extract page information"):
        try:
            if not target_url.strip(): st.warning("Enter a webpage URL first.")
            else:
                extracted = scrape_permitted_page(target_url.strip())
                st.success("Page extracted successfully.")
                st.write("**Page title:**", extracted.get("title", ""))
                st.write("**Headings:**")
                st.write(extracted.get("headings", []))
                st.write("**Links:**")
                st.dataframe(pd.DataFrame({"URL": extracted.get("links", [])}), use_container_width=True)
        except Exception as e: st.error(f"Extraction stopped: {e}")

elif page == "Analytics & Reports":
    st.subheader("Analytics Dashboard & Reports")
    st.markdown("""
    <style>
    [data-testid="stMetric"] {
        background-color: #e8f5e9 !important;
        padding: 20px !important;
        border-radius: 12px !important;
        border: 1px solid #a5d6a7 !important;
    }

    [data-testid="stMetricLabel"] {
        color: #1b5e20 !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricValue"] {
        color: #006b35 !important;
        font-weight: 800 !important;
    }
    
    """, unsafe_allow_html=True)       
    try:
        df, summary = analytics_summary()
        if df.empty:
            st.info("No booking data available yet. Add tourists, hotels and bookings to populate analytics.")
        else:
            a,b,c,d = st.columns(4)
            a.metric("Total bookings",summary["total_bookings"])
            b.metric("Confirmed",summary["confirmed_bookings"])
            c.metric("Confirmed revenue",f'₹{summary["revenue"]:,.2f}')
            d.metric("Popular destination",summary["top_destination"])
            monthly = df.groupby(df["check_in"].dt.to_period("M")).size().rename("Bookings").reset_index()
            monthly["check_in"] = monthly["check_in"].astype(str)
            st.subheader("Monthly booking trend")
            st.line_chart(monthly.set_index("check_in"))
            st.subheader("Destination popularity")
            st.bar_chart(df["destination"].value_counts())
        dest_sql = """SELECT h.destination, COUNT(DISTINCT b.booking_id) AS total_bookings, COUNT(DISTINCT b.booking_id) FILTER (WHERE b.status='CONFIRMED') AS confirmed_bookings, COALESCE(SUM(DISTINCT b.total_amount) FILTER (WHERE b.status='CONFIRMED'),0) AS revenue, ROUND(AVG(DISTINCT r.rating)::numeric,2) AS average_review_rating FROM hotels h LEFT JOIN bookings b ON b.hotel_id=h.hotel_id LEFT JOIN reviews r ON r.hotel_id=h.hotel_id GROUP BY h.destination ORDER BY total_bookings DESC"""
        hotel_sql = """SELECT h.hotel_name,h.destination,h.total_rooms,h.rating AS hotel_rating,COUNT(b.booking_id) AS total_bookings,COUNT(b.booking_id) FILTER (WHERE b.status='CONFIRMED') AS confirmed_bookings,COALESCE(SUM(b.total_amount) FILTER (WHERE b.status='CONFIRMED'),0) AS confirmed_revenue FROM hotels h LEFT JOIN bookings b ON b.hotel_id=h.hotel_id GROUP BY h.hotel_id ORDER BY total_bookings DESC"""
        booking_sql = """SELECT b.booking_code,t.full_name AS tourist_name,h.hotel_name,h.destination,b.check_in,b.check_out,b.rooms,b.guests,b.total_amount,b.status,b.created_at FROM bookings b JOIN tourists t ON t.tourist_id=b.tourist_id JOIN hotels h ON h.hotel_id=b.hotel_id ORDER BY b.created_at DESC"""
        destination_report = pd.DataFrame(safe_query(dest_sql))
        hotel_report = pd.DataFrame(safe_query(hotel_sql))
        booking_report = pd.DataFrame(safe_query(booking_sql))
        tab1,tab2,tab3 = st.tabs(["Destination-wise Report","Hotel-wise Report","Booking-wise Report"])
        with tab1:
            st.dataframe(destination_report,use_container_width=True)
            st.download_button("Download destination report CSV",destination_report.to_csv(index=False).encode("utf-8"),"destination_wise_report.csv","text/csv")
        with tab2:
            st.dataframe(hotel_report,use_container_width=True)
            st.download_button("Download hotel report CSV",hotel_report.to_csv(index=False).encode("utf-8"),"hotel_wise_report.csv","text/csv")
        with tab3:
            st.dataframe(booking_report,use_container_width=True)
            st.download_button("Download booking report CSV",booking_report.to_csv(index=False).encode("utf-8"),"booking_wise_report.csv","text/csv")
    except Exception as e: st.error(f"Analytics unavailable: {e}")
