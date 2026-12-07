
from classes.hotel_management import HotelManagement

# Create hotel management object
hotel = HotelManagement()

print("HOTEL MANAGEMENT SYSTEM TEST")

# Add a guest
guest = hotel.add_guest(
    "Rahul",
    25,
    "Male",
    "9598364525",
    "rahul1@gmail.com",
    "Visakhapatnam"
)

print("\nGUEST REGISTERED")
print(guest.display_details())

# Add a room
room = hotel.add_room(
    "Deluxe",
    2000
)

print("\nROOM ADDED")
print(room.display_details())

# Create a booking
booking = hotel.add_booking(
    guest.guest_id,
    room.room_number,
    "2026-11-20",
    "2026-11-23"
)

print("\nBOOKING CONFIRMED")
print(booking.display_details())

# Display all records
print("\nTOTAL GUESTS:", len(hotel.get_all_guests()))
print("TOTAL ROOMS:", len(hotel.get_all_rooms()))
print("TOTAL BOOKINGS:", len(hotel.get_all_bookings()))

# Test data persistence
hotel_again = HotelManagement()

print("\nPERSISTENCE TEST")
print("Guests after reload:", len(hotel_again.get_all_guests()))
print("Rooms after reload:", len(hotel_again.get_all_rooms()))
print("Bookings after reload:", len(hotel_again.get_all_bookings()))
