
from datetime import date
from decimal import Decimal


class Booking:
    """Class representing a hotel reservation."""

    BOOKING_STATUSES = [
        "Confirmed",
        "Checked-In",
        "Checked-Out",
        "Cancelled"
    ]

    def __init__(
        self,
        booking_id,
        guest_id,
        room_number,
        check_in,
        check_out,
        room_price,
        status="Confirmed"
    ):

        self.__booking_id = str(booking_id).strip()
        self.__guest_id = str(guest_id).strip()
        self.__room_number = str(room_number).strip()

        self.__check_in = self.validate_date(check_in)
        self.__check_out = self.validate_date(check_out)

        if self.__check_out <= self.__check_in:
            raise ValueError(
                "Check-out date must be after check-in date."
            )

        self.__room_price = Decimal(str(room_price))

        if not self.__room_price.is_finite() or self.__room_price < 0:
            raise ValueError("Invalid room price.")

        self.__room_price = self.__room_price.quantize(
            Decimal("0.01")
        )

        self.__status = self.validate_status(status)

        if not self.__booking_id or not self.__guest_id:
            raise ValueError("Booking ID and Guest ID are required.")

        if not self.__room_number:
            raise ValueError("Room number is required.")

    @staticmethod
    def validate_date(value):
        if isinstance(value, date):
            return value

        try:
            return date.fromisoformat(str(value))
        except (ValueError, TypeError):
            raise ValueError("Enter a valid date in YYYY-MM-DD format.")

    @staticmethod
    def validate_status(status):
        status = str(status).strip()

        if status not in Booking.BOOKING_STATUSES:
            raise ValueError("Invalid booking status.")

        return status

    @property
    def booking_id(self):
        return self.__booking_id

    @property
    def guest_id(self):
        return self.__guest_id

    @property
    def room_number(self):
        return self.__room_number

    @property
    def check_in(self):
        return self.__check_in

    @property
    def check_out(self):
        return self.__check_out

    @property
    def room_price(self):
        return self.__room_price

    @property
    def status(self):
        return self.__status

    def calculate_nights(self):
        return (self.__check_out - self.__check_in).days

    def calculate_room_cost(self):
        nights = self.calculate_nights()
        return self.__room_price * nights

    def check_overlap(self, other_booking):
        if self.__room_number != other_booking.room_number:
            return False

        if self.status == "Cancelled":
            return False

        if other_booking.status == "Cancelled":
            return False

        return (
            self.__check_in < other_booking.check_out
            and self.__check_out > other_booking.check_in
        )

    def update_status(self, new_status):
        new_status = self.validate_status(new_status)

        allowed_transitions = {
            "Confirmed": ["Checked-In", "Cancelled"],
            "Checked-In": ["Checked-Out"],
            "Checked-Out": [],
            "Cancelled": []
        }

        if new_status not in allowed_transitions[self.__status]:
            raise ValueError(
                f"Cannot change booking status from "
                f"{self.__status} to {new_status}."
            )

        self.__status = new_status

    def display_details(self):
        return {
            "Booking ID": self.__booking_id,
            "Guest ID": self.__guest_id,
            "Room Number": self.__room_number,
            "Check-in": self.__check_in.isoformat(),
            "Check-out": self.__check_out.isoformat(),
            "Nights": self.calculate_nights(),
            "Room Price": float(self.__room_price),
            "Total Room Cost": float(self.calculate_room_cost()),
            "Status": self.__status
        }
