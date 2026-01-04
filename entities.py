from enum import Enum
from datetime import datetime, date
from typing import Dict


class UserStatus(Enum):
    ACTIVE = "Active"
    BANNED = "Banned"
    ADMIN = "Admin"


class Memberships(Enum):
    BRONZE = "Bronze"
    SILVER = "Silver"
    GOLD = "Gold"
    BUSINESS = "Business"


class Category(Enum):
    KITCHEN = "Kitchen Appliances"
    LAUNDRY = "Laundry Appliances"
    CLEANING = "Cleaning Appliances"
    CLIMATE = "Climate Control"
    ENTERTAINMENT = "Home Entertainment"
    OTHER = "Other"


class User:
    def __init__(self, id: str, first_name: str, last_name: str, phone: str, password: str):
        self.id = id
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.password = password
        self.status = UserStatus.ACTIVE
        self.membership = Memberships.BRONZE
        self.registration_date = date.today()


class Appliance:
    def __init__(self, id: str, name: str, price: float, category: Category, description: str, amount: int):
        self.id = id
        self.name = name
        self.price = price
        self.category = category
        self.description = description
        self.amount = amount
        self.available = amount > 0


class Cart:
    def __init__(self, id: str, user_id: str):
        self.id = id
        self.user_id = user_id
        self.items: Dict[str, int] = {}  # appliance_id -> quantity


class Purchase:
    def __init__(self, id: str, user_id: str, items: Dict[str, int], total_amount: float, delivery_method: str):
        self.id = id
        self.user_id = user_id
        self.items = items  # appliance_id -> quantity
        self.total_amount = total_amount
        self.delivery_method = delivery_method
        self.created_at = datetime.now()