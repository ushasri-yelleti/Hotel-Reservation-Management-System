
import re


class Person:
    """Base class representing a person."""

    def __init__(self, name, age, gender, phone, email, address):
        self.__name = self.validate_name(name)
        self.__age = self.validate_age(age)
        self.__gender = self.validate_gender(gender)
        self.__phone = self.validate_phone(phone)
        self.__email = self.validate_email(email)
        self.__address = self.validate_address(address)

    # Name validation
    @staticmethod
    def validate_name(name):
        name = str(name).strip()
        if not name:
            raise ValueError("Name cannot be empty.")
        return name

    # Age validation
    @staticmethod
    def validate_age(age):
        try:
            age = int(age)
        except (ValueError, TypeError):
            raise ValueError("Age must be a valid number.")

        if age < 0 or age > 120:
            raise ValueError("Age must be between 0 and 120.")

        return age

    # Gender validation
    @staticmethod
    def validate_gender(gender):
        gender = str(gender).strip().capitalize()

        if gender not in ["Male", "Female", "Other"]:
            raise ValueError("Invalid gender.")

        return gender

    # Phone validation
    @staticmethod
    def validate_phone(phone):
        phone = str(phone).strip()

        if not re.fullmatch(r"[0-9]{10,15}", phone):
            raise ValueError("Phone number must contain 10 to 15 digits.")

        return phone

    # Email validation
    @staticmethod
    def validate_email(email):
        email = str(email).strip().lower()

        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

        if not re.fullmatch(pattern, email):
            raise ValueError("Enter a valid email address.")

        return email

    # Address validation
    @staticmethod
    def validate_address(address):
        address = str(address).strip()

        if not address:
            raise ValueError("Address cannot be empty.")

        return address

    # Getter methods
    @property
    def name(self):
        return self.__name

    @property
    def age(self):
        return self.__age

    @property
    def gender(self):
        return self.__gender

    @property
    def phone(self):
        return self.__phone

    @property
    def email(self):
        return self.__email

    @property
    def address(self):
        return self.__address

    # Update person information
    def update_person_details(self, name, age, gender):
        self.__name = self.validate_name(name)
        self.__age = self.validate_age(age)
        self.__gender = self.validate_gender(gender)

    def update_contact_details(self, phone, email, address):
        self.__phone = self.validate_phone(phone)
        self.__email = self.validate_email(email)
        self.__address = self.validate_address(address)

    # Method to display person information
    def display_details(self):
        return {
            "Name": self.__name,
            "Age": self.__age,
            "Gender": self.__gender,
            "Phone": self.__phone,
            "Email": self.__email,
            "Address": self.__address
        }

    def get_role(self):
        return "Person"
