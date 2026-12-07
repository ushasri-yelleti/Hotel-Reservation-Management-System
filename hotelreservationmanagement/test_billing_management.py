from classes.hotel_management import HotelManagement

hotel = HotelManagement()

print("\n===== BILLING MANAGEMENT TEST =====")

bookings = hotel.get_all_bookings()

if not bookings:
    print("No bookings found. Please create a booking first.")

else:
    print("\nAvailable Bookings:")

    for booking in bookings:
        print(
            booking.booking_id,
            "- Guest:", booking.guest_id,
            "- Room:", booking.room_number,
            "- Status:", booking.status
        )

    booking_id = input("\nEnter Booking ID to generate bill: ").strip()

    try:
        bill = hotel.create_bill(booking_id)

        print("\n===== BILL GENERATED SUCCESSFULLY =====")

        for key, value in bill.items():
            print(f"{key}: {value}")

    except Exception as e:
        print("\nError:", e)
        