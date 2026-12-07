
from classes.room import Room
from classes.booking import Booking


# Create a room object
room = Room(
    "101",
    "Deluxe",
    2000
)

print("ROOM INFORMATION")
print(room.display_details())


# Create a booking object
booking = Booking(
    "B001",
    "G001",
    "101",
    "2026-11-15",
    "2026-11-18",
    2000
)

print("\nBOOKING INFORMATION")
print(booking.display_details())

print("\nTotal Nights:", booking.calculate_nights())

print("Total Room Cost:", booking.calculate_room_cost())


# Test overlapping reservation
second_booking = Booking(
    "B002",
    "G002",
    "101",
    "2026-11-17",
    "2026-11-20",
    2000
)

print(
    "\nOverlapping Reservation:",
    booking.check_overlap(second_booking)
)
