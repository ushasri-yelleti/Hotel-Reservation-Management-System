
from classes.hotel_management import HotelManagement

hotel = HotelManagement()

print("\n===== CANCELLATION MANAGEMENT TEST =====")

bookings = [
    booking for booking in hotel.get_all_bookings()
    if booking.status == "Confirmed"
]

if not bookings:
    print("No confirmed bookings available for cancellation.")

else:
    print("\nAvailable Confirmed Bookings:")

    for booking in bookings:
        print(
            "Booking ID:", booking.booking_id,
            "| Guest ID:", booking.guest_id,
            "| Room:", booking.room_number,
            "| Status:", booking.status
        )

    booking_id = input("\nEnter Booking ID to cancel: ").strip()

    reason = input("Enter cancellation reason: ").strip()

    try:
        cancellation = hotel.cancel_booking(
            booking_id,
            reason
        )

        print("\n===== CANCELLATION SUCCESSFUL =====")
        print("Cancellation ID:", cancellation["cancellation_id"])
        print("Booking ID:", cancellation["booking_id"])
        print("Cancellation Date:", cancellation["cancellation_date"])
        print("Reason:", cancellation["reason"])

        booking = hotel.bookings[booking_id]

        print("\nUpdated Booking Status:", booking.status)

        room = hotel.search_room(booking.room_number)

        print("Updated Room Status:", room.status)

        print("\n===== CANCELLATION HISTORY =====")

        for record in hotel.get_all_cancellations():
            print(record)

    except ValueError as e:
        print("\nError:", e)

    except Exception as e:
        print("\nUnexpected Error:", e)
