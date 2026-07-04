import json
import os
import re
from datetime import datetime

# --- Core Data Model ---
class Contact:
    """Represents a single contact entry."""
    def __init__(self, name, phone, email, address, category="General"):
        self.name = name.strip().title()
        self.phone = phone.strip()
        self.email = email.strip().lower()
        self.address = address.strip()
        self.category = category.strip().capitalize()
        self.date_created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        """Converts contact instance to dictionary for JSON storage."""
        return self.__dict__

    @staticmethod
    def from_dict(data):
        """Creates a Contact instance from dictionary data."""
        return Contact(data["name"], data["phone"], data["email"], 
                       data["address"], data["category"])

# --- Core Logic Handler ---
class ContactBook:
    """Manages collection, validation, and JSON file I/O."""
    def __init__(self, storage_file="contacts.json"):
        self.storage_file = storage_file
        self.contacts = []
        self.load_from_file()

    def load_from_file(self):
        """Loads contacts from JSON file."""
        if os.path.exists(self.storage_file):
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                self.contacts = [Contact.from_dict(c) for c in json.load(f)]

    def save_to_file(self):
        """Saves current contacts to JSON file."""
        with open(self.storage_file, 'w', encoding='utf-8') as f:
            json.dump([c.to_dict() for c in self.contacts], f, indent=4)

    # --- CRUD Operations ---
    def add_contact(self, name, phone, email, address, category):
        """Validates and adds a new contact."""
        if not name.strip(): return False, "Name required."
        if any(c.name.lower() == name.lower() for c in self.contacts):
            return False, "Contact already exists."
        
        self.contacts.append(Contact(name, phone, email, address, category))
        self.save_to_file()
        return True, "Contact added."

    def view_all_contacts(self):
        """Returns sorted contact list."""
        return sorted(self.contacts, key=lambda x: x.name)

    def search_contacts(self, term):
        """Finds contacts by name, phone, or category."""
        term = term.lower()
        return [c for c in self.contacts if term in c.name.lower() or 
                term in c.phone or term in c.category.lower()]

    def update_contact(self, old_name, new_phone, new_email, new_address, new_category):
        """Updates an existing contact."""
        contact = next((c for c in self.contacts if c.name.lower() == old_name.lower()), None)
        if not contact: return False, "Contact not found."
        
        contact.phone = new_phone or contact.phone
        contact.email = new_email or contact.email
        contact.address = new_address or contact.address
        contact.category = new_category or contact.category
        self.save_to_file()
        return True, "Contact updated."

    def delete_contact(self, name):
        """Deletes a contact by name."""
        original_len = len(self.contacts)
        self.contacts = [c for c in self.contacts if c.name.lower() != name.lower()]
        if len(self.contacts) < original_len:
            self.save_to_file()
            return True, "Contact deleted."
        return False, "Contact not found."

# --- TUI / Main Program ---
def display_table(contacts):
    """Displays contact table."""
    if not contacts:
        print("\n--- No records ---")
        return
    print(f"\n{'Name':<20} | {'Phone':<15} | {'Email':<25}")
    print("-" * 65)
    for c in contacts:
        print(f"{c.name:<20} | {c.phone:<15} | {c.email:<25}")

def main():
    """Main application loop."""
    book = ContactBook()
    while True:
        print("\n1. Add | 2. View | 3. Search | 4. Update | 5. Delete | 6. Exit")
        choice = input("Choice: ")
        
        if choice == '1':
            name = input("Name: ")
            phone = input("Phone: ")
            email = input("Email: ")
            address = input("Address: ")
            cat = input("Category: ")
            print(book.add_contact(name, phone, email, address, cat)[1])
        elif choice == '2':
            display_table(book.view_all_contacts())
        elif choice == '3':
            results = book.search_contacts(input("Search: "))
            display_table(results)
        elif choice == '4':
            name = input("Name of contact to update: ")
            print(book.update_contact(name, input("New Phone: "), input("New Email: "), 
                                    input("New Address: "), input("New Cat: "))[1])
        elif choice == '5':
            print(book.delete_contact(input("Name to delete: "))[1])
        elif choice == '6': break

if __name__ == "__main__":
    main()