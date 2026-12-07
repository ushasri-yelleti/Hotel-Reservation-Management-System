import streamlit as st
import pandas as pd
from datetime import date, timedelta
from decimal import Decimal
from config import HOTEL_NAME, HOTEL_ADDRESS, HOTEL_PHONE
from classes.hotel_management import HotelManagement
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

def create_invoice_pdf(bill):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    normal_style = styles["Normal"]

    elements = []

    # Hotel heading
    elements.append(
        Paragraph(bill["Hotel Name"], title_style)
    )

    elements.append(
        Paragraph(
            bill["Hotel Address"],
            ParagraphStyle(
                "Address",
                parent=normal_style,
                alignment=TA_CENTER
            )
        )
    )

    elements.append(Spacer(1, 25))

    elements.append(
        Paragraph("HOTEL INVOICE", styles["Heading1"])
    )

    elements.append(Spacer(1, 12))

    # Booking information
    invoice_data = [
        ["Bill Number", bill["Bill Number"],
         "Bill Date", bill["Bill Date"]],
        ["Booking ID", bill["Booking ID"],
         "Guest ID", bill["Guest ID"]],
        ["Room Number", bill["Room Number"],
         "Number of Nights", str(bill["Number of Nights"])],
        ["Check-in Date", bill["Check-in Date"],
         "Check-out Date", bill["Check-out Date"]]
    ]

    invoice_table = Table(
        invoice_data,
        colWidths=[90, 145, 90, 145]
    )

    invoice_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#DCE6F1")),
        ("BACKGROUND", (2, 0), (2, -1),
         colors.HexColor("#DCE6F1")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    elements.append(invoice_table)
    elements.append(Spacer(1, 25))

    # Charges
    elements.append(
        Paragraph("Bill Breakdown", styles["Heading2"])
    )

    if bill.get("Legacy Invoice"):
        elements.append(Paragraph(
            "This invoice was created with an older version of the system. "
            "The original itemized breakdown was not saved; the stored grand total is preserved.",
            normal_style
        ))
        charge_data = [
            ["Description", "Amount"],
            ["Saved Grand Total", f"Rs. {bill['Grand Total']:.2f}"],
            ["Amount Paid", f"Rs. {bill['Amount Paid']:.2f}"],
            ["Remaining Balance", f"Rs. {bill['Balance']:.2f}"]
        ]
    else:
        charge_data = [
            ["Description", "Amount"],
            ["Room Charges", f"Rs. {bill['Room Charges']:.2f}"]
        ]

        for service in bill["Additional Services"]:
            charge_data.append([
                service["Service"],
                f"Rs. {service['Amount']:.2f}"
            ])

        charge_data.extend([
            ["Subtotal", f"Rs. {bill['Subtotal']:.2f}"],
            [
                f"Tax ({float(bill['Tax Rate']) * 100:.0f}%)",
                f"Rs. {bill['Tax Amount']:.2f}"
            ],
            ["Grand Total", f"Rs. {bill['Grand Total']:.2f}"],
            ["Amount Paid", f"Rs. {bill['Amount Paid']:.2f}"],
            ["Remaining Balance", f"Rs. {bill['Balance']:.2f}"]
        ])

    charge_table = Table(
        charge_data,
        colWidths=[330, 140]
    )

    charge_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, -3), (-1, -3),
         colors.HexColor("#DCE6F1")),
        ("FONTNAME", (0, -3), (-1, -3), "Helvetica-Bold")
    ]))

    elements.append(charge_table)
    elements.append(Spacer(1, 20))

    # Payment status
    elements.append(
        Paragraph(
            f"<b>Payment Status:</b> {bill['Payment Status']}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 35))

    elements.append(
        Paragraph(
            "Thank you for choosing Grand Palace Hotel!",
            ParagraphStyle(
                "Footer",
                parent=normal_style,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#17365D"),
                fontSize=11
            )
        )
    )

    pdf.build(elements)

    buffer.seek(0)

    return buffer

st.set_page_config(
    page_title="Hotel Management System",
    page_icon="🏨",
    layout="wide"
)

hotel = HotelManagement()

st.sidebar.title("🏨 Grand Palace Hotel")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigation Menu",
    [
        "Dashboard",
        "Guest Management",
        "Room Management",
        "Booking Management",
        "Payment Management",
        "Service Management",
        "Billing",
        "Cancellations"
    ]
)

# DASHBOARD


if menu == "Dashboard":

    st.title("🏨 " + HOTEL_NAME)
    st.write("Welcome to the Hotel Reservation Management System")
    st.markdown("---")

    # Fetch all hotel records
    guests = hotel.get_all_guests()
    rooms = hotel.get_all_rooms()
    bookings = hotel.get_all_bookings() 
    payments = hotel.get_all_payments()
    bills = hotel.get_all_bills()

    today = date.today()

    # Calculate room statistics
    total_guests = len(guests)
    total_rooms = len(rooms)
    total_bookings = len(bookings)

    available_rooms = sum(1 for r in rooms if r.status == "Available")
    booked_rooms = sum(1 for r in rooms if r.status == "Booked")
    occupied_rooms = sum(1 for r in rooms if r.status == "Occupied")
    maintenance_rooms = [
        r for r in rooms if r.status == "Maintenance"
    ]

    # Today's check-ins and check-outs
    todays_checkins = [
        b for b in bookings
        if b.check_in == today and b.status == "Confirmed"
    ]

    todays_checkouts = [
        b for b in bookings
        if b.check_out == today and b.status == "Checked-In"
    ]

    # Currently staying guests
    staying_guests = [
        b for b in bookings if b.status == "Checked-In"
    ]

    # Pending payments
    pending_payments = [
        p for p in payments if p.payment_status == "Pending"
    ]

    pending_amount = sum(
        float(p.amount) for p in pending_payments
    )

    paid_payments = [
        p for p in payments if p.payment_status == "Paid"
    ]

    total_revenue = sum(
        float(p.amount) for p in paid_payments
    )

    total_bill_amount = sum(
        float(b["grand_total"]) for b in bills
    )

    # HOTEL INFORMATION
    st.subheader("🏨 Hotel Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📍 Location")
        st.write(HOTEL_ADDRESS)

    with col2:
        st.info("📞 Contact")
        st.write(HOTEL_PHONE)

    with col3:
        st.info("🏢 System")
        st.write("Hotel Reservation Management")

    st.markdown("---")

    # HOTEL OVERVIEW
    st.subheader("📊 Hotel Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Guests", total_guests)

    with col2:
        st.metric("Total Rooms", total_rooms)

    with col3:
        st.metric("Total Bookings", total_bookings)

    with col4:
        st.metric("Available Rooms", available_rooms)

    st.markdown("---")

    # DAILY HOTEL OPERATIONS
    st.subheader("📅 Today's Hotel Operations")
    st.caption(f"Date: {today.strftime('%d %B %Y')}")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Today's Check-Ins", len(todays_checkins))

    with col2:
        st.metric("Today's Check-Outs", len(todays_checkouts))

    with col3:
        st.metric("Currently Staying", len(staying_guests))

    st.markdown("---")

    # CHECK-IN DETAILS
    st.subheader("🛎️ Today's Check-In Schedule")

    if todays_checkins:
        for b in todays_checkins:
            st.write(
                f"• Booking: {b.booking_id} | "
                f"Guest: {b.guest_id} | Room: {b.room_number}"
            )
    else:
        st.info("No check-ins scheduled for today.")

    # CHECK-OUT DETAILS
    st.subheader("🚪 Today's Check-Out Schedule")

    if todays_checkouts:
        for b in todays_checkouts:
            st.write(
                f"• Booking: {b.booking_id} | "
                f"Guest: {b.guest_id} | Room: {b.room_number}"
            )
    else:
        st.info("No check-outs scheduled for today.")

    st.markdown("---")

    # CURRENTLY STAYING GUESTS
    st.subheader("🏠 Currently Staying Guests")

    if staying_guests:
        for b in staying_guests:
            guest = hotel.guests.get(b.guest_id)
            guest_name = guest.name if guest else "Guest details unavailable"

            st.write(
                f"• {guest_name} | Booking: {b.booking_id} | "
                f"Room: {b.room_number}"
            )
    else:
        st.info("There are no guests currently checked in.")

    st.markdown("---")

    # ROOM MANAGEMENT OVERVIEW
    st.subheader("🛏️ Room Management")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Available Rooms", available_rooms)

    with col2:
        st.metric("Booked Rooms", booked_rooms)

    with col3:
        st.metric("Occupied Rooms", occupied_rooms)

    if maintenance_rooms:
        st.warning("Rooms Under Maintenance")

        for room in maintenance_rooms:
            st.write(f"• Room {room.room_number} - {room.room_type}")
    else:
        st.success("No rooms are currently under maintenance.")

    st.markdown("---")

    # PAYMENT MANAGEMENT
    st.subheader("💳 Payment Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Paid Payments", len(paid_payments))

    with col2:
        st.metric("Pending Payments", len(pending_payments))

    with col3:
        st.metric("Pending Amount", f"₹{pending_amount:,.2f}")

    if pending_payments:
        st.write("**Pending Payment Details**")

        for p in pending_payments:
            st.write(
                f"• Payment: {p.payment_id} | "
                f"Booking: {p.booking_id} | "
                f"Amount: ₹{float(p.amount):,.2f}"
            )
    else:
        st.success("All recorded payments are completed.")

    st.markdown("---")

    # FINANCIAL OVERVIEW
    st.subheader("💰 Financial Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Revenue Collected", f"₹{total_revenue:,.2f}")

    with col2:
        st.metric("Total Bills Generated", len(bills))

    with col3:
        st.metric("Total Bill Amount", f"₹{total_bill_amount:,.2f}")

    st.markdown("---")

    # BOOKING STATUS
    st.subheader("📋 Booking Status")

    confirmed = sum(1 for b in bookings if b.status == "Confirmed")
    checked_in = sum(1 for b in bookings if b.status == "Checked-In")
    checked_out = sum(1 for b in bookings if b.status == "Checked-Out")
    cancelled = sum(1 for b in bookings if b.status == "Cancelled")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Confirmed", confirmed)

    with col2:
        st.metric("Checked-In", checked_in)

    with col3:
        st.metric("Checked-Out", checked_out)

    with col4:
        st.metric("Cancelled", cancelled)

    st.markdown("---")
    st.subheader("📈 Data Analysis Summary")
    st.caption("Filter hotel activity by date and export the matching records as CSV.")

    default_start = today - timedelta(days=30)
    date_range = st.date_input(
        "Select analysis date range",
        value=(default_start, today),
        key="dashboard_analysis_range"
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        analysis_start, analysis_end = date_range
        try:
            analysis = hotel.get_analysis_summary(analysis_start, analysis_end)
            totals = analysis["totals"]
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Bookings", totals["bookings"])
            c2.metric("Payments Received", f"₹{totals['payments_received']:,.2f}")
            c3.metric("Service Charges", f"₹{totals['service_charges']:,.2f}")
            c4.metric("Bills Generated", f"₹{totals['billed_amount']:,.2f}")
            c5.metric("Cancellations", totals["cancellations"])

            analysis_df = pd.DataFrame(analysis["rows"])
            if not analysis_df.empty:
                st.dataframe(analysis_df, use_container_width=True)
            else:
                st.info("No records found for the selected date range.")

            csv_data = analysis_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Export Analysis as CSV",
                data=csv_data,
                file_name=f"hotel_analysis_{analysis_start}_{analysis_end}.csv",
                mime="text/csv",
                key="download_hotel_analysis"
            )
        except ValueError as error:
            st.error(str(error))
    else:
        st.info("Select both a start date and an end date to view the analysis.")

    if hotel.load_errors:
        with st.expander(f"Data file warnings ({len(hotel.load_errors)})"):
            st.warning(
                "Some malformed or inconsistent TXT records were skipped. "
                "Correct those rows in the relevant data file if you need to restore them."
            )
            for warning in hotel.load_errors:
                st.write(f"• {warning}")

    st.markdown("---")
    st.success("Welcome to Grand Palace Hotel Management System!")

# GUEST MANAGEMENT
elif menu == "Guest Management":
    st.title("👤 Guest Management")
    st.markdown("---")

    st.subheader("Register New Guest")

    with st.form("guest_registration_form"):
        name = st.text_input("Guest Name")
        age = st.number_input("Age", min_value=1, max_value=120, value=22)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        phone = st.text_input("Phone Number")
        email = st.text_input("Email Address")
        address = st.text_area("Address")

        submitted = st.form_submit_button("Register Guest")

        if submitted:
            try:
                guest = hotel.add_guest(
                    name, age, gender, phone, email, address
                )
                st.success(
                    f"Guest registered successfully! Guest ID: {guest.guest_id}"
                )
            except ValueError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"Unable to register guest: {e}")

    st.markdown("---")
    st.subheader("Registered Guests")

    guests = hotel.get_all_guests()

    if guests:
        guest_data = []

        for guest in guests:
            guest_data.append({
                "Guest ID": guest.guest_id,
                "Name": guest.name,
                "Age": guest.age,
                "Gender": guest.gender,
                "Phone": guest.phone,
                "Email": guest.email,
                "Address": guest.address
            })

        st.dataframe(pd.DataFrame(guest_data), use_container_width=True, hide_index=True)
    else:
        st.info("No guests registered yet.")

# ROOM MANAGEMENT
elif menu == "Room Management":
    st.title("🛏️ Room Management")
    st.markdown("---")

    st.subheader("Add New Room")

    with st.form("room_registration_form"):
        room_type = st.selectbox(
            "Select Room Type",
            ["Single", "Double", "Deluxe", "Suite"]
        )

        price = st.number_input(
            "Price Per Night (₹)",
            min_value=1.0,
            value=2000.0,
            step=100.0
        )

        submitted = st.form_submit_button("Add Room")

        if submitted:
            try:
                room = hotel.add_room(room_type, price)
                st.success(
                    f"Room added successfully! Room Number: {room.room_number}"
                )
            except ValueError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"Unable to add room: {e}")

    st.markdown("---")
    st.subheader("Room Information")

    rooms = hotel.get_all_rooms()

    if rooms:
        room_data = [room.display_details() for room in rooms]

        st.dataframe(
            pd.DataFrame(room_data),
            use_container_width=True,
            hide_index=True
        )

        available_count = sum(
            1 for room in rooms if room.status == "Available"
        )

        col1, col2 = st.columns(2)
        col1.metric("Total Rooms", len(rooms))
        col2.metric("Available Rooms", available_count)
    else:
        st.info("No rooms registered yet.")

# BOOKING MANAGEMENT
elif menu == "Booking Management":

    st.title("📅 Booking Management")
    st.markdown("---")

    st.subheader("Create New Booking")

    guests = hotel.get_all_guests()
    rooms = hotel.get_all_rooms()

    if not guests:
        st.warning("Please register a guest before creating a booking.")

    elif not rooms:
        st.warning("Please add a room before creating a booking.")

    else:
        guest_options = {
            f"{guest.guest_id} - {guest.name}": guest.guest_id
            for guest in guests
        }

        st.write("### 📅 Select Booking Dates")

        col1, col2 = st.columns(2)

        with col1:
            check_in = st.date_input(
                "Check-in Date",
                value=date.today(),
                min_value=date.today(),
                key="new_booking_checkin"
            )

        checkout_default = max(
            date.today() + timedelta(days=1),
            check_in + timedelta(days=1)
        )

        with col2:
            check_out = st.date_input(
                "Check-out Date",
                value=checkout_default,
                min_value=check_in + timedelta(days=1),
                key="new_booking_checkout"
            )

        st.markdown("---")

        if check_out <= check_in:
            st.error("Check-out must be after check-in.")

        else:
            available_rooms = hotel.get_available_rooms(
                check_in.isoformat(),
                check_out.isoformat()
            )

            st.subheader("🛏️ Available Rooms for Selected Dates")

            if not available_rooms:
                st.warning(
                    "No rooms are available for the selected dates."
                )

            else:
                room_options = {
                    f"{room.room_number} - {room.room_type} "
                    f"(₹{room.price}/night)": room.room_number
                    for room in available_rooms
                }

                st.success(
                    f"{len(available_rooms)} room(s) available "
                    "for your selected dates."
                )

                # BOOKING FORM
                with st.form("booking_form"):

                    guest_choices = (
                        ["-- Select a Guest --"]
                        + list(guest_options.keys())
                    )

                    selected_guest = st.selectbox(
                        "Select Guest",
                        guest_choices,
                        index=0
                    )

                    room_choices = (
                        ["-- Select a Room --"]
                        + list(room_options.keys())
                    )

                    selected_room = st.selectbox(
                        "Select Room",
                        room_choices,
                        index=0
                    )

                    submitted = st.form_submit_button(
                        "Confirm Booking"
                    )

                    if submitted:

                        if selected_guest == "-- Select a Guest --":
                            st.warning("Please select a guest.")

                        elif selected_room == "-- Select a Room --":
                            st.warning("Please select a room.")

                        else:
                            try:
                                booking = hotel.add_booking(
                                    guest_options[selected_guest],
                                    room_options[selected_room],
                                    check_in.isoformat(),
                                    check_out.isoformat()
                                )

                                st.success(
                                    "Booking confirmed successfully!"
                                )

                                st.write(
                                    "Booking ID:", booking.booking_id
                                )
                                st.write(
                                    "Guest ID:", booking.guest_id
                                )
                                st.write(
                                    "Room Number:", booking.room_number
                                )
                                st.write(
                                    "Number of Nights:",
                                    booking.calculate_nights()
                                )
                                st.write(
                                    "Total Room Cost:",
                                    f"₹{booking.calculate_room_cost():.2f}"
                                )

                            except ValueError as e:
                                st.error(str(e))

                            except Exception as e:
                                st.error(
                                    f"Unable to create booking: {e}"
                                )

    # ALL BOOKINGS
    st.markdown("---")
    st.subheader("All Bookings")

    bookings = hotel.get_all_bookings()

    if bookings:
        booking_data = []

        for booking in bookings:
            booking_data.append({
                "Booking ID": booking.booking_id,
                "Guest ID": booking.guest_id,
                "Room Number": booking.room_number,
                "Check-in": str(booking.check_in),
                "Check-out": str(booking.check_out),
                "Nights": booking.calculate_nights(),
                "Total Cost": f"₹{booking.calculate_room_cost():.2f}",
                "Status": booking.status
            })

        st.dataframe(
            pd.DataFrame(booking_data),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No bookings available.")

    # GUEST CHECK-IN
    st.markdown("---")
    st.subheader("🛎️ Guest Check-In")

    confirmed_bookings = [
        booking for booking in hotel.get_all_bookings()
        if booking.status == "Confirmed"
    ]

    if confirmed_bookings:
        booking_options = {
            f"{booking.booking_id} - Room {booking.room_number} - Guest {booking.guest_id}":
                booking.booking_id
            for booking in confirmed_bookings
        }

        selected_booking = st.selectbox(
            "Select Booking for Check-In",
            list(booking_options.keys())
        )

        if st.button("Check-In Guest"):
            try:
                booking_id = booking_options[selected_booking]

                booking = hotel.check_in_booking(booking_id)

                st.success(
                    f"Guest checked in successfully! Booking ID: {booking_id}"
                )

            except Exception as e:
                st.error(f"Unable to check in guest: {e}")

    else:
        st.info("No confirmed bookings available for check-in.")

    # GUEST CHECK-OUT
    st.markdown("---")
    st.subheader("🚪 Guest Check-Out")

    checked_in_bookings = [
        booking for booking in hotel.get_all_bookings()
        if booking.status == "Checked-In"
    ]

    if checked_in_bookings:
        checkout_options = {
            f"{booking.booking_id} - Room {booking.room_number} - Guest {booking.guest_id}":
                booking.booking_id
            for booking in checked_in_bookings
        }

        selected_checkout = st.selectbox(
            "Select Booking for Check-Out",
            list(checkout_options.keys())
        )

        if st.button("Check-Out Guest"):
            try:
                booking_id = checkout_options[selected_checkout]

                booking = hotel.check_out_booking(booking_id)

                st.success(
                    f"Guest checked out successfully! Booking ID: {booking_id}"
                )

                st.rerun()

            except Exception as e:
                st.error(f"Unable to check out guest: {e}")
    else:
        st.info("No checked-in guests available for check-out.")

# OTHER MODULES
    # ==================================
# PAYMENT MANAGEMENT
# ==================================


elif menu == "Payment Management":

    st.title("💳 Payment Management")
    st.markdown("---")

    bookings = hotel.get_all_bookings()

    active_bookings = [
        b for b in bookings
        if b.status != "Cancelled"
    ]

    if not active_bookings:
        st.warning("No active bookings available.")

    else:
        st.subheader("Add New Payment")

        booking_options = {
            f"{b.booking_id} - Guest: {b.guest_id} - Room: {b.room_number}": b
            for b in active_bookings
        }

        # IMPORTANT: Keep booking selection OUTSIDE the form.
        # This allows the balance to refresh immediately.
        selected_booking = st.selectbox(
            "Select Booking",
            list(booking_options.keys()),
            key="payment_booking_select"
        )

        booking = booking_options[selected_booking]

        # Calculate balance for the currently selected booking
        remaining_balance = hotel.get_remaining_balance(
            booking.booking_id
        )

        available_payment_amount = hotel.get_available_payment_amount(
            booking.booking_id
        )

        st.info(
            f"Outstanding Balance: ₹{remaining_balance:.2f} | "
            f"Available for a new payment: ₹{available_payment_amount:.2f}"
        )

        # Payment form contains only payment details
        with st.form(f"payment_form_{booking.booking_id}"):

            amount = st.number_input(
                "Payment Amount (₹)",
                min_value=0.01,
                max_value=float(available_payment_amount)
                if available_payment_amount > 0 else 0.01,
                value=float(
                    min(available_payment_amount, Decimal("1000.00"))
                ) if available_payment_amount > 0 else 0.01,
                step=100.0,
                disabled=available_payment_amount <= 0,
                key=f"payment_amount_{booking.booking_id}"
            )

            payment_method = st.selectbox(
                "Payment Method",
                ["Cash", "UPI", "Card"]
            )

            payment_status = st.selectbox(
                "Payment Status",
                ["Pending", "Paid", "Failed"]
            )

            submit_payment = st.form_submit_button(
                "Add Payment",
                disabled=available_payment_amount <= 0
            )

            if submit_payment:
                try:
                    payment = hotel.add_payment(
                        booking.booking_id,
                        amount,
                        payment_method,
                        payment_status
                    )

                    st.success("Payment recorded successfully!")

                    st.write("Payment ID:", payment.payment_id)
                    st.write("Booking ID:", payment.booking_id)
                    st.write("Amount:", f"₹{payment.amount:.2f}")
                    st.write("Payment Method:", payment.payment_method)
                    st.write("Payment Status:", payment.payment_status)

                except ValueError as e:
                    st.error(str(e))

                except Exception as e:
                    st.error(f"Unable to record payment: {e}")

    # UPDATE PENDING PAYMENT
    pending_items = [
        payment for payment in hotel.get_all_payments()
        if payment.payment_status == "Pending"
    ]

    if pending_items:
        st.markdown("---")
        st.subheader("Update Pending Payment")

        pending_options = {
            f"{item.payment_id} - Booking {item.booking_id} - ₹{item.amount:.2f}": item
            for item in pending_items
        }

        with st.form("update_payment_status_form"):
            selected_pending = st.selectbox(
                "Select Pending Payment",
                list(pending_options.keys())
            )

            new_payment_status = st.selectbox(
                "New Payment Status",
                ["Paid", "Failed"]
            )

            update_payment = st.form_submit_button(
                "Update Payment Status"
            )

            if update_payment:
                try:
                    updated = hotel.update_payment_status(
                        pending_options[selected_pending].payment_id,
                        new_payment_status
                    )

                    st.success(
                        f"Payment {updated.payment_id} updated to "
                        f"{updated.payment_status}."
                    )

                except ValueError as error:
                    st.error(str(error))

    # PAYMENT HISTORY
    st.markdown("---")
    st.subheader("Payment History")

    payments = hotel.get_all_payments()

    if payments:
        payment_data = []

        for payment in payments:
            payment_data.append({
                "Payment ID": payment.payment_id,
                "Booking ID": payment.booking_id,
                "Amount": f"₹{payment.amount:.2f}",
                "Payment Method": payment.payment_method,
                "Payment Status": payment.payment_status,
                "Payment Date": str(payment.payment_date)
            })

        st.dataframe(
            pd.DataFrame(payment_data),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No payment records available.")



# ==================================
# SERVICE MANAGEMENT
# ==================================

elif menu == "Service Management":

    st.title("🍽️ Service Management")
    st.markdown("---")

    bookings = hotel.get_all_bookings()

    if not bookings:
        st.warning("No bookings available. Create a booking first.")

    else:
        booking_options = {
            f"{b.booking_id} - Guest: {b.guest_id} - Room: {b.room_number}": b
            for b in bookings
            if b.status == "Checked-In"
        }

        if not booking_options:
            st.warning("Services can only be added to bookings that are currently checked in.")

        else:
            st.subheader("Add New Service")

            with st.form("service_form"):

                selected_booking = st.selectbox(
                    "Select Booking",
                    list(booking_options.keys())
                )

                service_name = st.selectbox(
                    "Select Service",
                    [
                        "Food",
                        "Laundry",
                        "Room Service",
                        "Extra Bed",
                        "Other Services"
                    ]
                )

                amount = st.number_input(
                    "Service Charge (₹)",
                    min_value=0.0,
                    value=500.0,
                    step=50.0
                )

                submit_service = st.form_submit_button(
                    "Add Service"
                )

                if submit_service:
                    try:
                        booking = booking_options[selected_booking]

                        service = hotel.add_service(
                            booking.booking_id,
                            service_name,
                            amount
                        )

                        st.success("Service added successfully!")

                        st.write("Service ID:", service["service_id"])
                        st.write("Booking ID:", service["booking_id"])
                        st.write("Service:", service["service_name"])
                        st.write("Amount:", f"₹{service['amount']:.2f}")

                    except ValueError as e:
                        st.error(str(e))

                    except Exception as e:
                        st.error(f"Unable to add service: {e}")

    # SERVICE HISTORY
    st.markdown("---")
    st.subheader("Service History")

    services = hotel.get_all_services()

    if services:
        service_data = []

        for service in services:
            service_data.append({
                "Service ID": service["service_id"],
                "Booking ID": service["booking_id"],
                "Service Name": service["service_name"],
                "Amount": f"₹{service['amount']:.2f}",
                "Service Date": service["service_date"]
            })

        st.dataframe(
            pd.DataFrame(service_data),
            use_container_width=True
        )

    else:
        st.info("No service records available.")

elif menu == "Billing":

    st.title("🧾 Billing Management")
    st.markdown("---")

    st.subheader("Generate New Bill")

    bookings = hotel.get_all_bookings()

    existing_booking_ids = {
        bill["booking_id"]
        for bill in hotel.get_all_bills()
    }

    available_bookings = [
        booking
        for booking in bookings
        if booking.status != "Cancelled"
        and booking.booking_id not in existing_booking_ids
    ]

    if available_bookings:

        booking_options = {
            f"{b.booking_id} - Guest: {b.guest_id} - Room: {b.room_number}": b
            for b in available_bookings
        }

        with st.form("billing_form"):

            selected_booking = st.selectbox(
                "Select Booking",
                list(booking_options.keys())
            )

            generate_bill = st.form_submit_button(
                "Generate Bill"
            )

            if generate_bill:

                try:
                    booking = booking_options[selected_booking]

                    bill = hotel.create_bill(
                        booking.booking_id
                    )
                    st.session_state["generated_bill"] = bill
                    st.success("Bill generated successfully!")

                    st.markdown("---")
                    st.subheader("Hotel Invoice")

                    st.write("Hotel Name:", bill["Hotel Name"])
                    st.write("Address:", bill["Hotel Address"])
                    st.write("Bill Number:", bill["Bill Number"])
                    st.write("Booking ID:", bill["Booking ID"])
                    st.write("Guest ID:", bill["Guest ID"])
                    st.write("Room Number:", bill["Room Number"])
                    st.write("Check-in:", bill["Check-in Date"])
                    st.write("Check-out:", bill["Check-out Date"])
                    st.write("Number of Nights:", bill["Number of Nights"])

                    st.markdown("---")
                    st.subheader("Bill Breakdown")

                    st.write(
                        "Room Charges:",
                        f"₹{bill['Room Charges']:.2f}"
                    )

                    st.write("Additional Services:")

                    if bill["Additional Services"]:

                        service_data = []

                        for service in bill["Additional Services"]:
                            service_data.append({
                                "Service": service["Service"],
                                "Amount": f"₹{service['Amount']:.2f}"
                            })

                        st.dataframe(
                            pd.DataFrame(service_data),
                            use_container_width=True
                        )

                    else:
                        st.info("No additional services.")

                    st.write(
                        "Additional Charges:",
                        f"₹{bill['Additional Charges']:.2f}"
                    )

                    st.write(
                        "Subtotal:",
                        f"₹{bill['Subtotal']:.2f}"
                    )

                    st.write(
                        f"Tax ({float(bill['Tax Rate']) * 100:.0f}%):",
                        f"₹{bill['Tax Amount']:.2f}"
                    )

                    st.markdown("---")

                    st.subheader(
                        f"Grand Total: ₹{bill['Grand Total']:.2f}"
                    )

                    st.write(
                        "Amount Paid:",
                        f"₹{bill['Amount Paid']:.2f}"
                    )

                    st.write(
                        "Remaining Balance:",
                        f"₹{bill['Balance']:.2f}"
                    )

                    st.write(
                        "Payment Status:",
                        bill["Payment Status"]
                    )

                    st.caption(
                        f"Bill Date: {bill['Bill Date']}"
                    )


                except ValueError as e:
                    st.error(str(e))

                except Exception as e:
                    st.error(f"Unable to generate bill: {e}")

    else:
        st.info(
            "No bookings available for new billing. "
            "All active bookings may already have bills."
        )

    # Printable PDF Invoice
    if st.session_state.get("generated_bill"):

        bill = st.session_state["generated_bill"]

        st.markdown("---")
        st.subheader("📄 Download Printable Invoice")

        pdf_file = create_invoice_pdf(bill)

        st.download_button(
            label="⬇️ Download Invoice PDF",
            data=pdf_file,
            file_name=f"Invoice_{bill['Bill Number']}.pdf",
            mime="application/pdf",
            key=f"download_invoice_{bill['Bill Number']}"
        )

    st.markdown("---")
    st.subheader("Bill History")

    saved_bills = hotel.get_all_bills()

    if saved_bills:

        bill_data = []

        for bill in saved_bills:

            bill_data.append({
                "Bill Number": bill["bill_number"],
                "Booking ID": bill["booking_id"],
                "Bill Date": bill["bill_date"],
                "Grand Total": f"₹{bill['grand_total']:.2f}"
            })

        st.dataframe(
            pd.DataFrame(bill_data),
            use_container_width=True
        )

    else:
        st.info("No bills generated yet.")

    if saved_bills:
        st.markdown("---")
        st.subheader("Reopen Saved Invoice")
        saved_bill_options = {
            f"{item['bill_number']} - Booking {item['booking_id']} - ₹{item['grand_total']:.2f}": item
            for item in saved_bills
        }
        selected_saved_bill = st.selectbox(
            "Select an invoice to view",
            list(saved_bill_options.keys()),
            key="reopen_saved_bill"
        )
        if st.button("View Saved Invoice", key="view_saved_invoice"):
            try:
                st.session_state["reopened_bill"] = hotel.get_bill_details(
                    saved_bill_options[selected_saved_bill]["bill_number"]
                )
            except ValueError as error:
                st.error(str(error))

        reopened_bill = st.session_state.get("reopened_bill")
        if reopened_bill:
            if reopened_bill.get("Legacy Invoice"):
                st.warning(
                    "This is an older invoice. Its original itemized breakdown was not saved; "
                    "the saved grand total is preserved."
                )
            st.write(f"**Invoice:** {reopened_bill['Bill Number']}")
            st.write(f"**Booking:** {reopened_bill['Booking ID']}")
            st.write(f"**Bill Date:** {reopened_bill['Bill Date']}")
            st.write(f"**Grand Total:** ₹{reopened_bill['Grand Total']:.2f}")
            st.write(f"**Amount Paid:** ₹{reopened_bill['Amount Paid']:.2f}")
            st.write(f"**Balance:** ₹{reopened_bill['Balance']:.2f}")
            st.write(f"**Payment Status:** {reopened_bill['Payment Status']}")
            reopened_pdf = create_invoice_pdf(reopened_bill)
            st.download_button(
                "⬇️ Download Saved Invoice PDF",
                data=reopened_pdf,
                file_name=f"Invoice_{reopened_bill['Bill Number']}.pdf",
                mime="application/pdf",
                key=f"download_saved_invoice_{reopened_bill['Bill Number']}"
            )

elif menu == "Cancellations":

    st.title("❌ Cancellation Management")
    st.markdown("---")

    st.subheader("Cancel a Booking")

    bookings = hotel.get_all_bookings()

    confirmed_bookings = [
        booking for booking in bookings
        if booking.status == "Confirmed"
    ]

    if confirmed_bookings:

        booking_options = {
            f"{b.booking_id} - Guest: {b.guest_id} - Room: {b.room_number}": b
            for b in confirmed_bookings
        }

        with st.form("cancellation_form"):

            selected_booking = st.selectbox(
                "Select Booking",
                list(booking_options.keys())
            )

            reason = st.text_area(
                "Reason for Cancellation",
                placeholder="Enter the reason for cancelling..."
            )

            submit_cancellation = st.form_submit_button(
                "Cancel Booking"
            )

            if submit_cancellation:

                try:
                    booking = booking_options[selected_booking]

                    cancellation = hotel.cancel_booking(
                        booking.booking_id,
                        reason
                    )

                    st.success("Booking cancelled successfully!")

                    st.write(
                        "Cancellation ID:",
                        cancellation["cancellation_id"]
                    )

                    st.write(
                        "Booking ID:",
                        cancellation["booking_id"]
                    )

                    st.write(
                        "Cancellation Date:",
                        cancellation["cancellation_date"]
                    )

                    st.write(
                        "Reason:",
                        cancellation["reason"]
                    )

                except ValueError as e:
                    st.error(str(e))

                except Exception as e:
                    st.error(f"Unable to cancel booking: {e}")

    else:
        st.info("No confirmed bookings available for cancellation.")

    st.markdown("---")

    st.subheader("Cancellation History")

    cancellations = hotel.get_all_cancellations()

    if cancellations:

        cancellation_data = []

        for cancellation in cancellations:

            cancellation_data.append({
                "Cancellation ID": cancellation["cancellation_id"],
                "Booking ID": cancellation["booking_id"],
                "Cancellation Date": cancellation["cancellation_date"],
                "Reason": cancellation["reason"]
            })

        st.dataframe(
            pd.DataFrame(cancellation_data),
            use_container_width=True
        )

    else:
        st.info("No cancellation records available.")
