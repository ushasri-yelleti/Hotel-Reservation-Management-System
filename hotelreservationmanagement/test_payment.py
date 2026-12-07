from classes.hotel_management import HotelManagement

hotel = HotelManagement()

bookings = hotel.get_all_bookings()

if not bookings:
    print("No bookings found. Create a booking first.")

else:
    booking = bookings[0]

    payment = hotel.add_payment(
        booking.booking_id,
        1000,
        "UPI",
        "Paid"
    )

    print("\nPAYMENT INFORMATION")
    print("Payment ID:", payment.payment_id)
    print("Booking ID:", payment.booking_id)
    print("Amount:", payment.amount)
    print("Payment Method:", payment.payment_method)
    print("Payment Status:", payment.payment_status)
    print("Payment Date:", payment.payment_date)

    print("\nALL PAYMENTS")

    for p in hotel.get_all_payments():
        print(p.display_details())