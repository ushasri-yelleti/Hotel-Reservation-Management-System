
from datetime import date
from decimal import Decimal, InvalidOperation


class Payment:
    """Class for managing hotel payments."""

    PAYMENT_METHODS = ["Cash", "UPI", "Card"]

    PAYMENT_STATUSES = ["Pending", "Paid", "Failed"]

    def __init__(
        self,
        payment_id,
        booking_id,
        amount,
        payment_method,
        payment_status="Pending",
        payment_date=None
    ):

        self.__payment_id = str(payment_id).strip()
        self.__booking_id = str(booking_id).strip()

        if not self.__payment_id or not self.__booking_id:
            raise ValueError("Payment ID and Booking ID are required.")

        self.__amount = self.validate_amount(amount)

        self.__payment_method = self.validate_method(
            payment_method
        )

        self.__payment_status = self.validate_status(
            payment_status
        )

        self.__payment_date = (
            date.today()
            if payment_date is None
            else self.validate_date(payment_date)
        )

    @staticmethod
    def validate_amount(amount):
        try:
            amount = Decimal(str(amount))
        except (InvalidOperation, ValueError):
            raise ValueError("Enter a valid payment amount.")

        if not amount.is_finite() or amount <= 0:
            raise ValueError("Payment amount must be greater than zero.")

        return amount.quantize(Decimal("0.01"))

    @staticmethod
    def validate_method(method):
        method = str(method).strip().upper()

        allowed_methods = {
            "CASH": "Cash",
            "UPI": "UPI",
            "CARD": "Card"
        }

        if method not in allowed_methods:
            raise ValueError("Invalid payment method.")

        return allowed_methods[method]

    @staticmethod
    def validate_status(status):
        status = str(status).strip().capitalize()

        if status not in Payment.PAYMENT_STATUSES:
            raise ValueError("Invalid payment status.")

        return status

    @staticmethod
    def validate_date(value):
        if isinstance(value, date):
            return value

        try:
            return date.fromisoformat(str(value))
        except (ValueError, TypeError):
            raise ValueError("Invalid payment date.")

    @property
    def payment_id(self):
        return self.__payment_id

    @property
    def booking_id(self):
        return self.__booking_id

    @property
    def amount(self):
        return self.__amount

    @property
    def payment_method(self):
        return self.__payment_method

    @property
    def payment_status(self):
        return self.__payment_status

    @property
    def payment_date(self):
        return self.__payment_date

    def update_payment_status(self, new_status):
        new_status = self.validate_status(new_status)

        if self.__payment_status != "Pending":
            raise ValueError(
                "Only pending payments can change status."
            )

        self.__payment_status = new_status

    def display_details(self):
        return {
            "Payment ID": self.__payment_id,
            "Booking ID": self.__booking_id,
            "Amount": float(self.__amount),
            "Payment Method": self.__payment_method,
            "Payment Status": self.__payment_status,
            "Payment Date": self.__payment_date.isoformat()
        }
