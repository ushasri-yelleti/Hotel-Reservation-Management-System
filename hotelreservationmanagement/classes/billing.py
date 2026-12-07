
from datetime import date
from decimal import Decimal, InvalidOperation

from config import HOTEL_NAME, HOTEL_ADDRESS, TAX_RATE


class Billing:
    """Class for generating hotel bills."""

    SERVICE_TYPES = [
        "Food",
        "Laundry",
        "Room Service",
        "Extra Bed",
        "Other Services"
    ]

    def __init__(self, bill_number, booking):
        self.__bill_number = str(bill_number).strip()

        if not self.__bill_number:
            raise ValueError("Bill number cannot be empty.")

        self.__booking = booking
        self.__services = []

        self.__tax_rate = Decimal(str(TAX_RATE))

        if (
            not self.__tax_rate.is_finite()
            or self.__tax_rate < 0
        ):
            raise ValueError("Invalid tax rate.")

    @staticmethod
    def validate_charge(amount):
        try:
            amount = Decimal(str(amount))
        except (InvalidOperation, ValueError):
            raise ValueError("Invalid service charge.")

        if not amount.is_finite() or amount < 0:
            raise ValueError(
                "Service charge cannot be negative."
            )

        return amount.quantize(Decimal("0.01"))

    def add_service(self, service_name, amount):
        service_name = str(service_name).strip().lower()

        allowed_services = {
            service.lower(): service
            for service in self.SERVICE_TYPES
        }

        if service_name not in allowed_services:
            raise ValueError("Invalid service type.")

        service_name = allowed_services[service_name]
        amount = self.validate_charge(amount)

        self.__services.append({
            "service_name": service_name,
            "amount": amount
        })

    def calculate_room_charges(self):
        return Decimal(
            str(self.__booking.calculate_room_cost())
        ).quantize(Decimal("0.01"))

    def calculate_service_charges(self):
        total = sum(
            (service["amount"] for service in self.__services),
            Decimal("0.00")
        )

        return total

    def calculate_subtotal(self):
        return (
            self.calculate_room_charges()
            + self.calculate_service_charges()
        )

    def calculate_tax(self):
        tax = self.calculate_subtotal() * self.__tax_rate

        return tax.quantize(Decimal("0.01"))

    def calculate_grand_total(self):
        return self.calculate_subtotal() + self.calculate_tax()

    def generate_bill(self, paid_amount=0):
        paid_amount = self.validate_charge(paid_amount)

        grand_total = self.calculate_grand_total()

        if paid_amount > grand_total:
            raise ValueError(
                "Paid amount cannot exceed the bill total."
            )

        if paid_amount == grand_total:
            payment_status = "Paid"
        elif paid_amount > 0:
            payment_status = "Partially Paid"
        else:
            payment_status = "Unpaid"

        return {
            "Hotel Name": HOTEL_NAME,
            "Hotel Address": HOTEL_ADDRESS,
            "Bill Number": self.__bill_number,
            "Booking ID": self.__booking.booking_id,
            "Guest ID": self.__booking.guest_id,
            "Room Number": self.__booking.room_number,
            "Check-in Date": self.__booking.check_in.isoformat(),
            "Check-out Date": self.__booking.check_out.isoformat(),
            "Number of Nights": self.__booking.calculate_nights(),
            "Room Charges": self.calculate_room_charges(),
            "Additional Services": [
                {
                    "Service": service["service_name"],
                    "Amount": service["amount"]
                }
                for service in self.__services
            ],
            "Additional Charges": self.calculate_service_charges(),
            "Subtotal": self.calculate_subtotal(),
            "Tax Rate": self.__tax_rate,
            "Tax Amount": self.calculate_tax(),
            "Grand Total": grand_total,
            "Amount Paid": paid_amount,
            "Balance": grand_total - paid_amount,
            "Payment Status": payment_status,
            "Bill Date": date.today().isoformat()
        }

    def display_bill(self, paid_amount=0):
        return self.generate_bill(paid_amount)
