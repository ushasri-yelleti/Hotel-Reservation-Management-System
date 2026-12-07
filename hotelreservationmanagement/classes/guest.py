
from classes.person import Person


class Guest(Person):
    """Guest class inheriting from Person."""

    def __init__(
        self,
        guest_id,
        name,
        age,
        gender,
        phone,
        email,
        address
    ):
        # Initialize parent class attributes
        super().__init__(
            name,
            age,
            gender,
            phone,
            email,
            address
        )

        self.__guest_id = str(guest_id).strip()

        if not self.__guest_id:
            raise ValueError("Guest ID cannot be empty.")

    @property
    def guest_id(self):
        return self.__guest_id

    # Method overriding
    def get_role(self):
        return "Registered Hotel Guest"

    # Overriding parent display method
    def display_details(self):
        details = super().display_details()

        details["Guest ID"] = self.__guest_id
        details["Role"] = self.get_role()

        return details

    def update_guest_details(
        self,
        name,
        age,
        gender,
        phone,
        email,
        address
    ):
        self.update_person_details(name, age, gender)
        self.update_contact_details(phone, email, address)
