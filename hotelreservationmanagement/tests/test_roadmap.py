import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import config
import classes.hotel_management as hm


class HotelRoadmapTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name)
        self.original_paths = {
            name: getattr(hm, name)
            for name in (
                "ROOMS_FILE", "GUESTS_FILE", "BOOKINGS_FILE",
                "PAYMENTS_FILE", "SERVICES_FILE", "BILLS_FILE",
                "CANCELLATIONS_FILE"
            )
        }
        for name in self.original_paths:
            filename = name.lower().replace("_file", "") + ".txt"
            setattr(hm, name, str(self.data_dir / filename))
            (self.data_dir / filename).write_text("", encoding="utf-8")
        self.hotel = hm.HotelManagement()
        guest = self.hotel.add_guest(
            "Test Guest", 30, "Other", "9000000001",
            "test@example.com", "Test City"
        )
        room = self.hotel.add_room("Single", 2000)
        self.booking = self.hotel.add_booking(
            guest.guest_id, room.room_number,
            "2027-01-10", "2027-01-12"
        )

    def tearDown(self):
        for name, value in self.original_paths.items():
            setattr(hm, name, value)
        self.temp_dir.cleanup()

    def test_date_aware_availability_allows_adjacent_dates(self):
        available = self.hotel.get_available_rooms("2027-01-12", "2027-01-14")
        self.assertEqual([r.room_number for r in available], [self.booking.room_number])

    def test_paid_payment_cannot_exceed_total(self):
        total = self.hotel._calculate_booking_total(self.booking.booking_id)
        self.hotel.add_payment(
            self.booking.booking_id, total, "UPI", "Paid"
        )
        with self.assertRaisesRegex(ValueError, "remaining balance"):
            self.hotel.add_payment(
                self.booking.booking_id, "0.01", "Cash", "Paid"
            )

    def test_pending_payments_reserve_balance_and_can_be_marked_paid(self):
        with self.assertRaisesRegex(ValueError, "remaining balance"):
            self.hotel.add_payment(
                self.booking.booking_id, "5000", "Cash", "Pending"
            )
        payment = self.hotel.add_payment(
            self.booking.booking_id, "3000", "Cash", "Pending"
        )
        with self.assertRaisesRegex(ValueError, "remaining balance"):
            self.hotel.add_payment(
                self.booking.booking_id, "1500", "UPI", "Pending"
            )
        self.hotel.update_payment_status(payment.payment_id, "Paid")
        self.assertEqual(payment.payment_status, "Paid")

    def test_services_require_checked_in_booking_and_lock_after_bill(self):
        with self.assertRaisesRegex(ValueError, "checked-in"):
            self.hotel.add_service(self.booking.booking_id, "Food", 100)
        self.booking.update_status("Checked-In")
        self.hotel.save_bookings()
        self.hotel.add_service(self.booking.booking_id, "Food", 100)
        bill = self.hotel.create_bill(self.booking.booking_id)
        reopened = self.hotel.get_bill_details(bill["Bill Number"])
        self.assertEqual(reopened["Grand Total"], bill["Grand Total"])
        pending = self.hotel.add_payment(
            self.booking.booking_id, bill["Grand Total"], "UPI", "Pending"
        )
        self.hotel.update_payment_status(pending.payment_id, "Paid")
        updated_invoice = self.hotel.get_bill_details(bill["Bill Number"])
        self.assertEqual(updated_invoice["Balance"], 0)

        reloaded_hotel = hm.HotelManagement()
        reopened_after_restart = reloaded_hotel.get_bill_details(bill["Bill Number"])
        self.assertEqual(
            reopened_after_restart["Grand Total"], bill["Grand Total"]
        )
        self.assertEqual(reopened_after_restart["Balance"], 0)
        with self.assertRaisesRegex(ValueError, "after the invoice"):
            self.hotel.add_service(self.booking.booking_id, "Laundry", 50)

    def test_malformed_txt_rows_are_skipped_and_reported(self):
        with open(hm.GUESTS_FILE, "a", encoding="utf-8") as file:
            file.write("BROKEN|ROW\n")
        reloaded = hm.HotelManagement()
        self.assertTrue(any("guests.txt row" in item for item in reloaded.load_errors))
        self.assertEqual(len(reloaded.guests), 1)

    def test_legacy_four_column_invoice_keeps_saved_total(self):
        with open(hm.BILLS_FILE, "a", encoding="utf-8") as file:
            file.write(
                f"BL0001|{self.booking.booking_id}|2027-01-10|4200.00\n"
            )
        reloaded = hm.HotelManagement()
        legacy = reloaded.get_bill_details("BL0001")
        self.assertTrue(legacy["Legacy Invoice"])
        self.assertEqual(str(legacy["Grand Total"]), "4200.00")

    def test_analysis_date_filter_returns_csv_ready_rows(self):
        summary = self.hotel.get_analysis_summary("2027-01-10", "2027-01-10")
        self.assertEqual(summary["totals"]["bookings"], 1)
        self.assertEqual(summary["rows"][0]["Record Type"], "Booking")


if __name__ == "__main__":
    unittest.main()
