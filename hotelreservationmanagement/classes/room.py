
from decimal import Decimal, InvalidOperation


class Room:
    """Class representing a hotel room."""

    ROOM_TYPES = ["Single", "Double", "Deluxe", "Suite"]

    ROOM_STATUSES = [
        "Available",
        "Booked",
        "Occupied",
        "Maintenance"
    ]

    def __init__(self, room_number, room_type, price, status="Available"):

        self.__room_number = str(room_number).strip()
        self.__room_type = self.validate_room_type(room_type)
        self.__price = self.validate_price(price)
        self.__status = self.validate_status(status)

        if not self.__room_number:
            raise ValueError("Room number cannot be empty.")

    @staticmethod
    def validate_room_type(room_type):
        room_type = str(room_type).strip().capitalize()

        if room_type not in Room.ROOM_TYPES:
            raise ValueError("Invalid room type.")

        return room_type

    @staticmethod
    def validate_price(price):
        try:
            price = Decimal(str(price))
        except (InvalidOperation, ValueError):
            raise ValueError("Enter a valid room price.")

        if not price.is_finite() or price < 0:
            raise ValueError("Room price cannot be negative.")

        return price.quantize(Decimal("0.01"))

    @staticmethod
    def validate_status(status):
        status = str(status).strip().capitalize()

        if status not in Room.ROOM_STATUSES:
            raise ValueError("Invalid room status.")

        return status

    @property
    def room_number(self):
        return self.__room_number

    @property
    def room_type(self):
        return self.__room_type

    @property
    def price(self):
        return self.__price

    @property
    def status(self):
        return self.__status

    def update_room_details(self, room_type, price):
        self.__room_type = self.validate_room_type(room_type)
        self.__price = self.validate_price(price)

    def update_status(self, new_status):
        self.__status = self.validate_status(new_status)

    def is_available(self):
        return self.__status == "Available"

    def display_details(self):
        return {
            "Room Number": self.__room_number,
            "Room Type": self.__room_type,
            "Price Per Night": float(self.__price),
            "Status": self.__status
        }
