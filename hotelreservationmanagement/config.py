
import os

# Get the project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data directory
DATA_DIR = os.path.join(BASE_DIR, "data")

# Hotel details
HOTEL_NAME = "Grand Palace Hotel"
HOTEL_ADDRESS = "Visakhapatnam, Andhra Pradesh"
HOTEL_PHONE = "9876543210"

# Tax percentage
TAX_RATE = 0.05

# File paths
ROOMS_FILE = os.path.join(DATA_DIR, "rooms.txt")
GUESTS_FILE = os.path.join(DATA_DIR, "guests.txt")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.txt")
PAYMENTS_FILE = os.path.join(DATA_DIR, "payments.txt")
SERVICES_FILE = os.path.join(DATA_DIR, "services.txt")
BILLS_FILE = os.path.join(DATA_DIR, "bills.txt")
CANCELLATIONS_FILE = os.path.join(DATA_DIR, "cancellations.txt")

# Create data directory if it does not exist
os.makedirs(DATA_DIR, exist_ok=True)

# Create missing TXT files without overwriting existing records
DATA_FILES = [
    ROOMS_FILE,
    GUESTS_FILE,
    BOOKINGS_FILE,
    PAYMENTS_FILE,
    SERVICES_FILE,
    BILLS_FILE,
    CANCELLATIONS_FILE
]

for file_path in DATA_FILES:
    if not os.path.exists(file_path):
        with open(file_path, "x", encoding="utf-8") as file:
            pass
