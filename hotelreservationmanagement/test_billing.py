
from classes.booking import Booking
from classes.payment import Payment
from classes.billing import Billing


# Create a sample booking
booking = Booking(
    "B001",
    "G001",
    "101",
    "2026-11-15",
    "2026-11-18",
    2000
)


# Create a billing object
bill = Billing("BILL001", booking)


# Add additional services
bill.add_service("Food", 500)
bill.add_service("Laundry", 200)


# Generate bill
print("HOTEL BILL")
print("-" * 40)

bill_details = bill.generate_bill()

for key, value in bill_details.items():
    print(f"{key}: {value}")


# Create payment
payment = Payment(
    "P001",
    "B001",
    7035,
    "UPI",
    "Paid"
)

print("\nPAYMENT INFORMATION")
print("-" * 40)

print(payment.display_details())
