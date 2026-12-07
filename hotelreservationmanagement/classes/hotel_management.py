import os
import csv
import random
import tempfile
from datetime import date
from decimal import Decimal
from classes.guest import Guest
from classes.room import Room
from classes.booking import Booking
from classes.payment import Payment
from classes.billing import Billing
from config import (
    ROOMS_FILE,
    GUESTS_FILE,
    BOOKINGS_FILE,
    PAYMENTS_FILE,
    SERVICES_FILE,
    BILLS_FILE,
    CANCELLATIONS_FILE
)


class HotelManagement:
    """Central controller for hotel operations and TXT storage."""

    def __init__(self):
        self.guests = {}
        self.rooms = {}
        self.bookings = {}
        self.payments = {}
        self.services = {}
        self.bills = {}
        self.cancellations = {}
        self.load_errors = []
        self.load_all_records()

    # --------------------------------
    # TXT FILE HANDLING
    # --------------------------------

    def read_records(self, file_path):
        """Read pipe-delimited TXT records, skipping malformed physical lines."""
        records = []
        try:
            with open(file_path, "r", encoding="utf-8", newline="") as file:
                for line_number, line in enumerate(file, start=1):
                    try:
                        row = next(csv.reader(
                            [line], delimiter="|", strict=True
                        ))
                        if not row or all(field == "" for field in row):
                            continue
                        if any("\\n" in field or "\\r" in field for field in row):
                            raise ValueError("record contains a newline")
                        records.append(row)
                    except (csv.Error, ValueError) as error:
                        message = f"{os.path.basename(file_path)} line {line_number}: {error}"
                        if hasattr(self, "load_errors"):
                            self.load_errors.append(message)
                        print(message)
        except FileNotFoundError:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "x", encoding="utf-8"):
                pass
        except OSError as error:
            raise RuntimeError(
                f"Unable to read {file_path}: {error}"
            ) from error
        return records

    def write_records(self, file_path, records):
        """Safely replace a TXT file with updated records."""

        directory = os.path.dirname(file_path)
        os.makedirs(directory, exist_ok=True)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                newline="",
                encoding="utf-8",
                dir=directory,
                delete=False
            ) as file:

                temp_path = file.name
                writer = csv.writer(file, delimiter="|")

                writer.writerows(records)

                file.flush()
                os.fsync(file.fileno())

            os.replace(temp_path, file_path)

        except OSError as error:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

            raise RuntimeError(
                f"Unable to save {file_path}: {error}"
            ) from error

    def load_all_records(self):
        """Load all saved records when the application starts."""

        self.guests.clear()
        self.rooms.clear()
        self.bookings.clear()
        self.payments.clear()
        self.services.clear()
        self.bills.clear()
        self.cancellations.clear()
        self.load_errors = []
        self.load_guests()
        self.load_rooms()
        self.load_bookings()
        self.load_payments()
        self.load_services()
        self.load_bills()
        self.load_cancellations()
    # --------------------------------
    # ID GENERATION
    # --------------------------------

    def generate_id(self, prefix, existing_ids):
        """Generate a unique ID."""

        existing_ids = set(existing_ids)

        while True:
            new_id = prefix + str(
                random.randint(1000, 9999)
            )

            if new_id not in existing_ids:
                return new_id

    # --------------------------------
    # GUEST MANAGEMENT
    # --------------------------------

    def load_guests(self):
        for row_number, row in enumerate(self.read_records(GUESTS_FILE), start=1):
            try:
                if len(row) != 7:
                    raise ValueError("expected 7 fields")
                guest = Guest(*row)
                if guest.guest_id in self.guests:
                    raise ValueError("duplicate guest ID")
                self.guests[guest.guest_id] = guest
            except Exception as error:
                self.load_errors.append(f"guests.txt row {row_number}: {error}")
                print(self.load_errors[-1])

    def add_guest(
        self,
        name,
        age,
        gender,
        phone,
        email,
        address
    ):

        guest_id = self.generate_id(
            "G",
            self.guests.keys()
        )

        guest = Guest(
            guest_id,
            name,
            age,
            gender,
            phone,
            email,
            address
        )

        if any(
            existing.phone == guest.phone
            for existing in self.guests.values()
        ):
            raise ValueError("Phone number is already registered.")

        records = self.read_records(GUESTS_FILE)

        records.append([
            guest.guest_id,
            guest.name,
            str(guest.age),
            guest.gender,
            guest.phone,
            guest.email,
            guest.address
        ])

        self.write_records(GUESTS_FILE, records)

        self.guests[guest_id] = guest

        return guest

    def load_guest_by_id(self, guest_id):

        return self.guests.get(str(guest_id).strip())

    def search_guest_by_phone(self, phone):

        phone = str(phone).strip()

        for guest in self.guests.values():

            if guest.phone == phone:
                return guest

        return None

    def get_all_guests(self):

        return list(self.guests.values())

    def update_guest(
        self,
        guest_id,
        name,
        age,
        gender,
        phone,
        email,
        address
    ):

        guest_id = str(guest_id).strip()
        guest = self.guests.get(guest_id)

        if guest is None:
            raise ValueError("Guest not found.")

        phone = Guest(
            guest_id,
            name,
            age,
            gender,
            phone,
            email,
            address
        ).phone

        existing = self.search_guest_by_phone(phone)

        if existing and existing.guest_id != guest_id:
            raise ValueError("Phone number already belongs to another guest.")

        guest.update_guest_details(
            name,
            age,
            gender,
            phone,
            email,
            address
        )

        records = [
            [
                g.guest_id,
                g.name,
                str(g.age),
                g.gender,
                g.phone,
                g.email,
                g.address
            ]
            for g in self.guests.values()
        ]

        self.write_records(GUESTS_FILE, records)

        return guest

    # --------------------------------
    # ROOM MANAGEMENT
    # --------------------------------

    def load_rooms(self):
        for row_number, row in enumerate(self.read_records(ROOMS_FILE), start=1):
            try:
                if len(row) != 4:
                    raise ValueError("expected 4 fields")
                room = Room(*row)
                if room.room_number in self.rooms:
                    raise ValueError("duplicate room number")
                self.rooms[room.room_number] = room
            except Exception as error:
                self.load_errors.append(f"rooms.txt row {row_number}: {error}")
                print(self.load_errors[-1])

    def add_room(self, room_type, price):

        room_number = self.generate_id(
            "R",
            self.rooms.keys()
        )

        room = Room(
            room_number,
            room_type,
            price
        )

        records = self.read_records(ROOMS_FILE)

        records.append([
            room.room_number,
            room.room_type,
            str(room.price),
            room.status
        ])

        self.write_records(ROOMS_FILE, records)

        self.rooms[room_number] = room

        return room

    def get_all_rooms(self):

        return list(self.rooms.values())

    def search_room(self, room_number):

        return self.rooms.get(str(room_number).strip())

    def update_room(self, room_number, room_type, price):

        room = self.search_room(room_number)

        if room is None:
            raise ValueError("Room not found.")

        if room.status == "Occupied":
            raise ValueError("Cannot update an occupied room.")

        room.update_room_details(room_type, price)

        records = [
            [
                r.room_number,
                r.room_type,
                str(r.price),
                r.status
            ]
            for r in self.rooms.values()
        ]

        self.write_records(ROOMS_FILE, records)

        return room

    def save_room_status(self, room):

        records = [
            [
                r.room_number,
                r.room_type,
                str(r.price),
                r.status
            ]
            for r in self.rooms.values()
        ]

        self.write_records(ROOMS_FILE, records)

    # --------------------------------
    # BOOKING MANAGEMENT
    # --------------------------------

    def load_bookings(self):
        self.bookings = {}
        for row_number, row in enumerate(self.read_records(BOOKINGS_FILE), start=1):
            try:
                if len(row) not in (7, 8):
                    raise ValueError("expected 7 or 8 fields")
                booking = Booking(*row[:7])
                if booking.booking_id in self.bookings:
                    raise ValueError("duplicate booking ID")
                if booking.guest_id not in self.guests:
                    raise ValueError("referenced guest does not exist")
                if booking.room_number not in self.rooms:
                    raise ValueError("referenced room does not exist")
                self.bookings[booking.booking_id] = booking
            except Exception as error:
                self.load_errors.append(f"bookings.txt row {row_number}: {error}")
                print(self.load_errors[-1])

    def get_available_rooms(self, check_in, check_out):
        """Return rooms available for the requested date range."""

        available_rooms = []

        for room in self.rooms.values():

            # Maintenance rooms cannot be reserved
            if room.status == "Maintenance":
                continue

            # Create a temporary booking to reuse the overlap rule
            requested_booking = Booking(
                "TEMP",
                "TEMP",
                room.room_number,
                check_in,
                check_out,
                room.price
            )

            # Check whether another active booking overlaps
            has_conflict = any(
                requested_booking.check_overlap(existing)
                for existing in self.bookings.values()
            )

            if not has_conflict:
                available_rooms.append(room)

        return available_rooms
    
    def add_booking(
            self,
            guest_id,
            room_number,
            check_in,
            check_out
        ):

        guest_id = str(guest_id).strip()
        room_number = str(room_number).strip()

        if guest_id not in self.guests:
            raise ValueError("Guest is not registered.")

        room = self.search_room(room_number)

        if room is None:
            raise ValueError("Room not found.")

        if room.status == "Maintenance":
            raise ValueError("Room is under maintenance.")

        booking_id = self.generate_id(
            "B",
            self.bookings.keys()
        )

        new_booking = Booking(
            booking_id,
            guest_id,
            room_number,
            check_in,
            check_out,
            room.price
        )
# Check for overlapping reservations
        for existing in self.bookings.values():

            if new_booking.check_overlap(existing):
                raise ValueError(
                    "This room already has a conflicting reservation."
                )

    # Save booking to TXT file
        records = self.read_records(BOOKINGS_FILE)

        records.append([
            new_booking.booking_id,
            new_booking.guest_id,
            new_booking.room_number,
            new_booking.check_in.isoformat(),
            new_booking.check_out.isoformat(),
            str(new_booking.room_price),
            new_booking.status,
            str(new_booking.calculate_nights())
        ])

        self.write_records(BOOKINGS_FILE, records)

    # Update in-memory booking records
        self.bookings[booking_id] = new_booking

    # Update room status without overwriting Occupied
        if room.status == "Available":
            room.update_status("Booked")

        self.save_room_status(room)

        return new_booking
    def get_all_bookings(self):
         return list(self.bookings.values())

    def save_bookings(self):
        """Save all booking records to the bookings TXT file."""

        records = []

        for booking in self.bookings.values():
            records.append([
                booking.booking_id,
                booking.guest_id,
                booking.room_number,
                booking.check_in.isoformat(),
                booking.check_out.isoformat(),
                str(booking.room_price),
                booking.status,
                str(booking.calculate_nights())
            ])

        self.write_records(BOOKINGS_FILE, records)


    # --------------------------------
    # PAYMENT MANAGEMENT
    # --------------------------------

    def load_payments(self):
        self.payments = {}
        for row_number, row in enumerate(self.read_records(PAYMENTS_FILE), start=1):
            try:
                if len(row) not in (5, 6):
                    raise ValueError("expected 5 or 6 fields")
                payment = Payment(*row[:6])
                if payment.payment_id in self.payments:
                    raise ValueError("duplicate payment ID")
                if payment.booking_id not in self.bookings:
                    raise ValueError("referenced booking does not exist")
                self.payments[payment.payment_id] = payment
            except Exception as error:
                self.load_errors.append(f"payments.txt row {row_number}: {error}")
                print(self.load_errors[-1])

    def _paid_amount_for_booking(self, booking_id, exclude_payment_id=None):
        return sum(
            (payment.amount for payment in self.payments.values()
             if payment.booking_id == booking_id
             and payment.payment_status == "Paid"
             and payment.payment_id != exclude_payment_id),
            Decimal("0.00")
        )

    def _pending_amount_for_booking(self, booking_id):
        return sum(
            (payment.amount for payment in self.payments.values()
             if payment.booking_id == booking_id
             and payment.payment_status == "Pending"),
            Decimal("0.00")
        )

    def _calculate_booking_total(self, booking_id):
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise ValueError("Booking not found.")
        billing = Billing("TEMP", booking)
        for service in self.get_services_by_booking(booking_id):
            billing.add_service(service["service_name"], service["amount"])
        return billing.calculate_grand_total()

    def get_remaining_balance(self, booking_id):
        booking_id = str(booking_id).strip()
        bill = next((b for b in self.bills.values()
                     if b["booking_id"] == booking_id), None)
        total_due = bill["grand_total"] if bill else self._calculate_booking_total(booking_id)
        return max(Decimal("0.00"), total_due - self._paid_amount_for_booking(booking_id))

    def get_available_payment_amount(self, booking_id):
        booking_id = str(booking_id).strip()
        bill = next((b for b in self.bills.values()
                     if b["booking_id"] == booking_id), None)
        total_due = bill["grand_total"] if bill else self._calculate_booking_total(booking_id)
        reserved = (
            self._paid_amount_for_booking(booking_id)
            + self._pending_amount_for_booking(booking_id)
        )
        return max(Decimal("0.00"), total_due - reserved)

    def add_payment(self, booking_id, amount, payment_method, payment_status="Pending"):
        booking_id = str(booking_id).strip()
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise ValueError("Booking not found.")
        if booking.status == "Cancelled":
            raise ValueError("Payments cannot be added to a cancelled booking.")

        payment = Payment(
            self.generate_id("P", self.payments.keys()),
            booking_id, amount, payment_method, payment_status
        )

        if payment.payment_status in ("Pending", "Paid"):
            bill = next((b for b in self.bills.values()
                         if b["booking_id"] == booking_id), None)
            total_due = bill["grand_total"] if bill else self._calculate_booking_total(booking_id)
            already_reserved = (
                self._paid_amount_for_booking(booking_id)
                + self._pending_amount_for_booking(booking_id)
            )
            available_balance = total_due - already_reserved
            if payment.amount > available_balance:
                raise ValueError(
                    f"Payment exceeds the remaining balance of ₹{max(Decimal('0.00'), available_balance):.2f}."
                )

        records = self.read_records(PAYMENTS_FILE)
        records.append([
            payment.payment_id, payment.booking_id, str(payment.amount),
            payment.payment_method, payment.payment_status,
            payment.payment_date.isoformat()
        ])
        self.write_records(PAYMENTS_FILE, records)
        self.payments[payment.payment_id] = payment
        return payment

    def get_all_payments(self):

        return list(self.payments.values())

    def search_payment(self, payment_id):

        return self.payments.get(str(payment_id).strip())

    def update_payment_status(self, payment_id, new_status):
        payment = self.search_payment(payment_id)
        if payment is None:
            raise ValueError("Payment not found.")

        new_status = Payment.validate_status(new_status)
        if payment.payment_status != "Pending":
            raise ValueError("Only pending payments can change status.")
        booking = self.bookings.get(payment.booking_id)
        if booking is None or booking.status == "Cancelled":
            raise ValueError("This booking cannot receive a payment.")

        if new_status == "Paid":
            bill = next((b for b in self.bills.values()
                         if b["booking_id"] == payment.booking_id), None)
            total_due = bill["grand_total"] if bill else self._calculate_booking_total(payment.booking_id)
            already_paid = self._paid_amount_for_booking(
                payment.booking_id, exclude_payment_id=payment.payment_id
            )
            if already_paid + payment.amount > total_due:
                raise ValueError(
                    f"Payment exceeds the remaining balance of ₹{(total_due - already_paid):.2f}."
                )

        payment.update_payment_status(new_status)
        records = [[
            p.payment_id, p.booking_id, str(p.amount), p.payment_method,
            p.payment_status, p.payment_date.isoformat()
        ] for p in self.payments.values()]
        self.write_records(PAYMENTS_FILE, records)
        return payment

    def load_services(self):
        self.services = {}
        for row_number, row in enumerate(self.read_records(SERVICES_FILE), start=1):
            try:
                if len(row) != 5:
                    raise ValueError("expected 5 fields")
                service_id, booking_id, service_name, amount, service_date = row
                if booking_id not in self.bookings:
                    raise ValueError("referenced booking does not exist")
                amount = Billing.validate_charge(amount)
                parsed_date = date.fromisoformat(service_date)
                if not service_id.strip() or not service_name.strip():
                    raise ValueError("service ID and name are required")
                if service_id in self.services:
                    raise ValueError("duplicate service ID")
                self.services[service_id] = {
                    "service_id": service_id,
                    "booking_id": booking_id,
                    "service_name": service_name,
                    "amount": amount,
                    "service_date": parsed_date.isoformat()
                }
            except Exception as error:
                self.load_errors.append(f"services.txt row {row_number}: {error}")
                print(self.load_errors[-1])

    def add_service(self, booking_id, service_name, amount):
        booking_id = str(booking_id).strip()
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise ValueError("Booking not found.")
        if booking.status != "Checked-In":
            raise ValueError("Services can only be added to checked-in bookings.")
        if any(b["booking_id"] == booking_id for b in self.bills.values()):
            raise ValueError("Services cannot be added after the invoice is generated.")

        billing = Billing("TEMP", booking)
        billing.add_service(service_name, amount)
        allowed_names = {name.lower(): name for name in Billing.SERVICE_TYPES}
        service_name = allowed_names[str(service_name).strip().lower()]
        amount = Billing.validate_charge(amount)
        service_id = self.generate_id("S", self.services.keys())
        service = {
            "service_id": service_id,
            "booking_id": booking_id,
            "service_name": service_name,
            "amount": amount,
            "service_date": date.today().isoformat()
        }
        records = self.read_records(SERVICES_FILE)
        records.append([
            service_id, booking_id, service_name, str(amount),
            service["service_date"]
        ])
        self.write_records(SERVICES_FILE, records)
        self.services[service_id] = service
        return service

    def get_all_services(self):

        return list(self.services.values())

    def get_services_by_booking(self, booking_id):

        return [
            service
            for service in self.services.values()
            if service["booking_id"] == str(booking_id).strip()
        ]

       # --------------------------------
    # BILLING MANAGEMENT
    # --------------------------------

    def load_bills(self):
        self.bills = {}
        for row_number, row in enumerate(self.read_records(BILLS_FILE), start=1):
            try:
                if len(row) == 4:
                    bill_number, booking_id, bill_date, grand_total = row
                    bill = {
                        "bill_number": bill_number,
                        "booking_id": booking_id,
                        "bill_date": date.fromisoformat(bill_date).isoformat(),
                        "grand_total": Billing.validate_charge(grand_total),
                        "legacy": True
                    }
                elif len(row) == 9:
                    (bill_number, booking_id, bill_date, room_charges,
                     service_charges, subtotal, tax_rate, tax_amount,
                     grand_total) = row
                    bill = {
                        "bill_number": bill_number,
                        "booking_id": booking_id,
                        "bill_date": date.fromisoformat(bill_date).isoformat(),
                        "room_charges": Billing.validate_charge(room_charges),
                        "service_charges": Billing.validate_charge(service_charges),
                        "subtotal": Billing.validate_charge(subtotal),
                        "tax_rate": Decimal(tax_rate),
                        "tax_amount": Billing.validate_charge(tax_amount),
                        "grand_total": Billing.validate_charge(grand_total),
                        "legacy": False
                    }
                else:
                    raise ValueError("expected 4 legacy fields or 9 invoice fields")
                if bill_number in self.bills:
                    raise ValueError("duplicate bill number")
                if booking_id not in self.bookings:
                    raise ValueError("referenced booking does not exist")
                self.bills[bill_number] = bill
            except Exception as error:
                self.load_errors.append(f"bills.txt row {row_number}: {error}")
                print(self.load_errors[-1])

    def create_bill(self, booking_id):
        booking_id = str(booking_id).strip()
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise ValueError("Booking not found.")
        if booking.status == "Cancelled":
            raise ValueError("Cannot generate a bill for a cancelled booking.")
        if any(b["booking_id"] == booking_id for b in self.bills.values()):
            raise ValueError("A bill already exists for this booking.")

        bill_number = self.generate_id("BL", self.bills.keys())
        billing = Billing(bill_number, booking)
        services = self.get_services_by_booking(booking_id)
        for service in services:
            billing.add_service(service["service_name"], service["amount"])

        paid_amount = self._paid_amount_for_booking(booking_id)
        bill = billing.generate_bill(paid_amount)
        record = {
            "bill_number": bill_number,
            "booking_id": booking_id,
            "bill_date": bill["Bill Date"],
            "room_charges": bill["Room Charges"],
            "service_charges": bill["Additional Charges"],
            "subtotal": bill["Subtotal"],
            "tax_rate": bill["Tax Rate"],
            "tax_amount": bill["Tax Amount"],
            "grand_total": bill["Grand Total"],
            "legacy": False
        }
        records = self.read_records(BILLS_FILE)
        records.append([
            bill_number, booking_id, bill["Bill Date"],
            str(bill["Room Charges"]), str(bill["Additional Charges"]),
            str(bill["Subtotal"]), str(bill["Tax Rate"]),
            str(bill["Tax Amount"]), str(bill["Grand Total"])
        ])
        self.write_records(BILLS_FILE, records)
        self.bills[bill_number] = record
        return bill

    def get_bill_details(self, bill_number):
        bill_record = self.bills.get(str(bill_number).strip())
        if bill_record is None:
            raise ValueError("Bill not found.")
        booking = self.bookings.get(bill_record["booking_id"])
        if booking is None:
            raise ValueError("The booking linked to this bill is missing.")

        billing = Billing(bill_record["bill_number"], booking)
        for service in self.get_services_by_booking(booking.booking_id):
            billing.add_service(service["service_name"], service["amount"])
        paid_amount = self._paid_amount_for_booking(booking.booking_id)
        saved_total = bill_record["grand_total"]
        if paid_amount > saved_total:
            raise ValueError("Recorded paid payments exceed the saved invoice total.")

        is_legacy = bool(bill_record.get("legacy", False))
        result = billing.generate_bill(Decimal("0.00") if is_legacy else paid_amount)
        result["Bill Date"] = bill_record["bill_date"]
        result["Legacy Invoice"] = is_legacy

        if is_legacy:
            # Old four-column bill files stored only the final total.
            # Do not present a reconstructed itemization as original data.
            result["Room Charges"] = Decimal("0.00")
            result["Additional Services"] = []
            result["Additional Charges"] = Decimal("0.00")
            result["Subtotal"] = Decimal("0.00")
            result["Tax Amount"] = Decimal("0.00")
            result["Grand Total"] = saved_total
            result["Amount Paid"] = paid_amount
            result["Balance"] = saved_total - paid_amount
        elif result["Grand Total"] != saved_total:
            result["Grand Total"] = saved_total
            result["Balance"] = saved_total - paid_amount

        result["Payment Status"] = (
            "Paid" if result["Balance"] == 0
            else "Partially Paid" if paid_amount > 0
            else "Unpaid"
        )
        return result

    def get_all_bills(self):

        return list(self.bills.values())


    # --------------------------------
    # CANCELLATION MANAGEMENT
    # --------------------------------

    def load_cancellations(self):
        self.cancellations = {}
        for row_number, row in enumerate(self.read_records(CANCELLATIONS_FILE), start=1):
            try:
                if len(row) != 4:
                    raise ValueError("expected 4 fields")
                cancellation_id, booking_id, cancellation_date, reason = row
                date.fromisoformat(cancellation_date)
                if booking_id not in self.bookings:
                    raise ValueError("referenced booking does not exist")
                if cancellation_id in self.cancellations:
                    raise ValueError("duplicate cancellation ID")
                self.cancellations[cancellation_id] = {
                    "cancellation_id": cancellation_id,
                    "booking_id": booking_id,
                    "cancellation_date": cancellation_date,
                    "reason": reason
                }
            except Exception as error:
                self.load_errors.append(f"cancellations.txt row {row_number}: {error}")
                print(self.load_errors[-1])

    def check_in_booking(self, booking_id):

        booking_id = str(booking_id).strip()

        booking = self.bookings.get(booking_id)

        if booking is None:
            raise ValueError("Booking not found.")

        if booking.status != "Confirmed":
            raise ValueError(
                "Only confirmed bookings can be checked in."
            )

        # Check-in is allowed only on the arrival date
        if date.today() < booking.check_in:
            raise ValueError(
                "Early check-in is not allowed. "
                "Please check in on the booking arrival date."
            )

        if date.today() > booking.check_in:
            raise ValueError(
                "The booking arrival date has passed. "
                "Please update the booking dates before check-in."
            )

        room = self.rooms.get(booking.room_number)

        if room is None:
            raise ValueError("Room not found.")

        # Check whether another guest is occupying this room
        for other in self.bookings.values():

            if (
                other.booking_id != booking_id
                and other.room_number == booking.room_number
                and other.status == "Checked-In"
            ):
                raise ValueError(
                    "This room is already occupied by another guest."
                )

        # Update booking status
        booking.update_status("Checked-In")

        self.save_bookings()

        # Update room status
        room.update_status("Occupied")

        self.save_room_status(room)

        return booking


    def check_out_booking(self, booking_id):

        booking_id = str(booking_id).strip()

        booking = self.bookings.get(booking_id)

        if booking is None:
            raise ValueError("Booking not found.")

        if booking.status != "Checked-In":
            raise ValueError(
                "Only checked-in bookings can be checked out."
            )

        room = self.rooms.get(booking.room_number)

        if room is None:
            raise ValueError("Room not found.")

        # Update booking status
        booking.update_status("Checked-Out")

        self.save_bookings()

        # Check other active reservations for this room
        other_bookings = [
            b for b in self.bookings.values()
            if b.room_number == booking.room_number
            and b.booking_id != booking_id
            and b.status in ["Confirmed", "Checked-In"]
        ]

        if any(
            b.status == "Checked-In"
            for b in other_bookings
        ):
            room.update_status("Occupied")

        elif other_bookings:
            room.update_status("Booked")

        else:
            room.update_status("Available")

        self.save_room_status(room)

        return booking

    def cancel_booking(self, booking_id, reason):

        booking_id = str(booking_id).strip()
        reason = str(reason).strip()

        booking = self.bookings.get(booking_id)

        if booking is None:
            raise ValueError("Booking not found.")

        if booking.status != "Confirmed":
            raise ValueError(
                "Only confirmed bookings can be cancelled."
            )

        if not reason:
            raise ValueError("Please enter a cancellation reason.")

        # Update booking status
        booking.update_status("Cancelled")

        # Save updated booking records
        booking_records = []

        for b in self.bookings.values():
            booking_records.append([
                b.booking_id,
                b.guest_id,
                b.room_number,
                b.check_in.isoformat(),
                b.check_out.isoformat(),
                str(b.room_price),
                b.status,
                str(b.calculate_nights())
            ])

        self.write_records(BOOKINGS_FILE, booking_records)

        # Check other reservations for this room
        room = self.rooms.get(booking.room_number)

        if room is not None:

            other_bookings = [
                b for b in self.bookings.values()
                if b.room_number == booking.room_number
                and b.booking_id != booking_id
                and b.status in ["Confirmed", "Checked-In"]
            ]

            if any(b.status == "Checked-In" for b in other_bookings):
                room.update_status("Occupied")

            elif other_bookings:
                room.update_status("Booked")

            else:
                room.update_status("Available")

            self.save_room_status(room)

        # Create cancellation record
        cancellation_id = self.generate_id(
            "C",
            self.cancellations.keys()
        )

        cancellation = {
            "cancellation_id": cancellation_id,
            "booking_id": booking_id,
            "cancellation_date": date.today().isoformat(),
            "reason": reason
        }

        records = self.read_records(CANCELLATIONS_FILE)

        records.append([
            cancellation["cancellation_id"],
            cancellation["booking_id"],
            cancellation["cancellation_date"],
            cancellation["reason"]
        ])

        self.write_records(CANCELLATIONS_FILE, records)

        self.cancellations[cancellation_id] = cancellation

        return cancellation

    def get_analysis_summary(self, start_date, end_date):
        """Return date-filtered operational and financial rows for dashboard export."""
        start_date = Booking.validate_date(start_date)
        end_date = Booking.validate_date(end_date)
        if end_date < start_date:
            raise ValueError("End date must be on or after start date.")

        rows = []
        for booking in self.bookings.values():
            if start_date <= booking.check_in <= end_date:
                rows.append({
                    "Record Type": "Booking",
                    "Reference ID": booking.booking_id,
                    "Booking ID": booking.booking_id,
                    "Date": booking.check_in.isoformat(),
                    "Description": f"Room {booking.room_number} reservation",
                    "Amount (INR)": float(booking.calculate_room_cost()),
                    "Status": booking.status
                })

        for payment in self.payments.values():
            if start_date <= payment.payment_date <= end_date:
                rows.append({
                    "Record Type": "Payment",
                    "Reference ID": payment.payment_id,
                    "Booking ID": payment.booking_id,
                    "Date": payment.payment_date.isoformat(),
                    "Description": payment.payment_method,
                    "Amount (INR)": float(payment.amount),
                    "Status": payment.payment_status
                })

        for service in self.services.values():
            service_day = date.fromisoformat(service["service_date"])
            if start_date <= service_day <= end_date:
                rows.append({
                    "Record Type": "Service",
                    "Reference ID": service["service_id"],
                    "Booking ID": service["booking_id"],
                    "Date": service["service_date"],
                    "Description": service["service_name"],
                    "Amount (INR)": float(service["amount"]),
                    "Status": "Recorded"
                })

        for bill in self.bills.values():
            bill_day = date.fromisoformat(bill["bill_date"])
            if start_date <= bill_day <= end_date:
                rows.append({
                    "Record Type": "Bill",
                    "Reference ID": bill["bill_number"],
                    "Booking ID": bill["booking_id"],
                    "Date": bill["bill_date"],
                    "Description": "Invoice generated",
                    "Amount (INR)": float(bill["grand_total"]),
                    "Status": "Generated"
                })

        for cancellation in self.cancellations.values():
            cancel_day = date.fromisoformat(cancellation["cancellation_date"])
            if start_date <= cancel_day <= end_date:
                rows.append({
                    "Record Type": "Cancellation",
                    "Reference ID": cancellation["cancellation_id"],
                    "Booking ID": cancellation["booking_id"],
                    "Date": cancellation["cancellation_date"],
                    "Description": cancellation["reason"],
                    "Amount (INR)": 0.0,
                    "Status": "Cancelled"
                })

        rows.sort(key=lambda item: (item["Date"], item["Record Type"], item["Reference ID"]))
        totals = {
            "bookings": sum(1 for r in rows if r["Record Type"] == "Booking"),
            "payments_received": sum(
                r["Amount (INR)"] for r in rows
                if r["Record Type"] == "Payment" and r["Status"] == "Paid"
            ),
            "service_charges": sum(
                r["Amount (INR)"] for r in rows if r["Record Type"] == "Service"
            ),
            "billed_amount": sum(
                r["Amount (INR)"] for r in rows if r["Record Type"] == "Bill"
            ),
            "cancellations": sum(1 for r in rows if r["Record Type"] == "Cancellation")
        }
        return {"rows": rows, "totals": totals}

    def get_all_cancellations(self):

        return list(self.cancellations.values())

