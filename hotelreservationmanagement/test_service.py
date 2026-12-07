from classes.hotel_management import HotelManagement

hotel = HotelManagement()

bookings = hotel.get_all_bookings()

if not bookings:
    print("No bookings found. Create a booking first.")

else:
    booking = bookings[0]

    service = hotel.add_service(
        booking.booking_id,
        "Food",
        500
    )

    print("\nSERVICE INFORMATION")
    print("Service ID:", service["service_id"])
    print("Booking ID:", service["booking_id"])
    print("Service Name:", service["service_name"])
    print("Amount:", service["amount"])
    print("Service Date:", service["service_date"])

    print("\nALL SERVICES")

    for s in hotel.get_all_services():
        print(s)