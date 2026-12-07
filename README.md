# 🏨 Hotel Reservation Management System

A Python-based **Hotel Reservation Management System** developed using Streamlit and Object-Oriented Programming (OOP). This application simplifies hotel operations by managing guests, rooms, reservations, payments, services, billing, and cancellations through a user-friendly dashboard.

## 📌 Project Overview

The Hotel Reservation Management System is designed to automate the daily operations of a hotel. It provides a centralized platform to manage hotel information, track room availability, handle reservations, process payments, and generate bills.

The application uses text files (`.txt`) for data storage, making it a lightweight system without requiring an external database.

## ✨ Features

### 1. Dashboard
- Overview of hotel operations.
- Summary cards for guests, rooms, bookings, and revenue.
- Quick access to management modules.

### 2. Guest Management
- Add new guest details.
- View registered guests.
- Search and manage guest records.

### 3. Room Management
- Add and manage hotel rooms.
- Manage room types: Single, Double, Deluxe, and Suite.
- Track room status: Available, Booked, Occupied, and Maintenance.

### 4. Booking Management
- Create new room reservations.
- Check room availability based on check-in and check-out dates.
- Prevent overlapping reservations.
- Manage booking status.
- Handle guest check-in and check-out.

### 5. Payment Management
- Record guest payments.
- Support Cash, UPI, and Card payment methods.
- Track Paid, Pending, and Failed payment statuses.
- Calculate remaining payment balances.

### 6. Service Management
- Manage additional hotel services.
- Support Food, Laundry, Room Service, Extra Bed, and Other Services.
- Add service charges to guest bills.

### 7. Billing Management
- Generate bills for reservations.
- Calculate room charges and additional service charges.
- Apply tax calculations.
- Track total amount, amount paid, and outstanding balance.
- Generate downloadable PDF invoices.

### 8. Cancellation Management
- Cancel existing reservations.
- Record cancellation details and reasons.
- Update booking and room statuses accordingly.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Pandas | Data handling and tabular display |
| Object-Oriented Programming | Code organization and modularity |
| CSV Module | Reading and writing text-file records |
| ReportLab | PDF invoice generation |
| Git & GitHub | Version control and project hosting |

## 📂 Project Structure

```text
Hotel-Reservation-Management-System/
│
├── app.py
├── config.py
│
├── classes/
│   ├── __init__.py
│   ├── guest.py
│   ├── room.py
│   ├── booking.py
│   ├── payment.py
│   ├── service.py
│   └── hotel_management.py
│
├── data/
│   ├── guests.txt
│   ├── rooms.txt
│   ├── bookings.txt
│   ├── payments.txt
│   ├── services.txt
│   ├── bills.txt
│   └── cancellations.txt
│
├── requirements.txt
└── README.md
```

*Note: The structure above is illustrative. Adjust filenames and folders to match the actual project repository.*

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or above
- pip package manager
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/ushasri-yelleti/Hotel-Reservation-Management-System.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Hotel-Reservation-Management-System
```

### Step 3: Install Dependencies

```bash
pip install streamlit pandas reportlab
```

Alternatively, if a `requirements.txt` file is available:

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
streamlit run app.py
```

The application will open in your default web browser.

## 💾 Data Storage

The application uses pipe-delimited text files (`.txt`) to store information.

Separate files are maintained for:
- Guest records
- Room records
- Booking records
- Payment records
- Service records
- Billing records
- Cancellation records

This approach provides simple file-based persistence without requiring a database server.

## 🎯 Project Objectives

- Simplify hotel reservation and room management.
- Reduce manual record-keeping.
- Improve room availability tracking.
- Maintain organized guest and payment information.
- Automate billing and invoice generation.
- Provide an easy-to-use interface for hotel administration.

## 🚀 Future Enhancements

- User authentication and role-based access.
- Database integration using MySQL or PostgreSQL.
- Online room reservations.
- Email and SMS booking notifications.
- Advanced reporting and analytics.

## 👩‍💻 Developed By

**Usha Sri Yelleti**

MCA Graduate

## 📄 License

This project is developed for academic and learning purposes.
