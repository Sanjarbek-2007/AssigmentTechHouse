import datetime
import json
import os
import uuid

from entities import Memberships, User, Appliance, Category, Cart, UserStatus, Purchase

DATA_DIR = "data"


# =========================
# FILE HANDLING
# =========================

def ensure_file(filename):
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        with open(path, "w") as f:
            json.dump([], f)
    return path


# =========================
# JSON REPOSITORY
# =========================

class JsonRepository:
    def __init__(self, filename, to_dict, from_dict):
        self.path = ensure_file(filename)
        self.to_dict = to_dict
        self.from_dict = from_dict

    def load_all(self):
        try:
            with open(self.path, "r") as f:
                data = json.load(f)
                return [self.from_dict(item) for item in data]
        except Exception as e:
            print(f"Warning: Failed to load {self.path}: {e}")
            return []

    def save_all(self, objects):
        try:
            with open(self.path, "w") as f:
                json.dump([self.to_dict(o) for o in objects], f, indent=4)
        except Exception as e:
            print(f"Error: Failed to save to {self.path}: {e}")
            return False
        return True

    def add(self, obj):
        data = self.load_all()
        data.append(obj)
        return self.save_all(data)

    def get_by_id(self, obj_id):
        for obj in self.load_all():
            if str(obj.id) == str(obj_id):
                return obj
        return None

    def update(self, obj):
        data = self.load_all()
        for i, item in enumerate(data):
            if str(item.id) == str(obj.id):
                data[i] = obj
                return self.save_all(data)
        return False


# =========================
# SERIALIZATION
# =========================

def user_to_dict(u: User):
    return {
        "id": str(u.id),
        "first_name": u.first_name,
        "last_name": u.last_name,
        "phone": u.phone,
        "password": u.password,
        "status": u.status.name,
        "membership": u.membership.name,
        "registration_date": u.registration_date.isoformat()
    }


def dict_to_user(d):
    u = User(d["id"], d["first_name"], d["last_name"], d["phone"], d["password"])
    u.status = UserStatus[d.get("status", "ACTIVE")]
    u.membership = Memberships[d["membership"]]
    u.registration_date = datetime.date.fromisoformat(d["registration_date"])
    return u


def appliance_to_dict(a: Appliance):
    return {
        "id": str(a.id),
        "name": a.name,
        "price": a.price,
        "category": a.category.name,
        "description": a.description,
        "amount": a.amount,
        "available": a.available
    }


def dict_to_appliance(d):
    a = Appliance(
        d["id"], d["name"], d["price"],
        Category[d["category"]], d["description"], d["amount"]
    )
    a.available = d.get("available", True)
    return a


def cart_to_dict(c: Cart):
    return {
        "id": str(c.id),
        "user_id": str(c.user_id),
        "items": c.items
    }


def dict_to_cart(d):
    c = Cart(d["id"], d["user_id"])
    c.items = d.get("items", {})
    return c


def purchase_to_dict(p: Purchase):
    return {
        "id": str(p.id),
        "user_id": str(p.user_id),
        "items": p.items,
        "total_amount": p.total_amount,
        "delivery_method": p.delivery_method,
        "created_at": p.created_at.isoformat()
    }


def dict_to_purchase(d):
    p = Purchase(
        d["id"],
        d["user_id"],
        d["items"],
        d["total_amount"],
        d["delivery_method"]
    )
    p.created_at = datetime.datetime.fromisoformat(d["created_at"])
    return p


# =========================
# REPOSITORIES
# =========================

user_repo = JsonRepository("users.json", user_to_dict, dict_to_user)
appliance_repo = JsonRepository("appliances.json", appliance_to_dict, dict_to_appliance)
cart_repo = JsonRepository("carts.json", cart_to_dict, dict_to_cart)
purchase_repo = JsonRepository("purchases.json", purchase_to_dict, dict_to_purchase)


# =========================
# USER METHODS
# =========================

def get_all_users():
    return user_repo.load_all()


def get_user(user_id):
    return user_repo.get_by_id(user_id)


def get_user_by_phonenumber(phone):
    for u in get_all_users():
        if u.phone == phone:
            return u
    return None


def add_user(user):
    return user_repo.add(user)


def ban_user(user_id):
    user = get_user(user_id)
    if user:
        user.status = UserStatus.BANNED
        return user_repo.update(user)
    return False


def activate_user(user_id):
    user = get_user(user_id)
    if user:
        user.status = UserStatus.ACTIVE
        return user_repo.update(user)
    return False


def update_user(user):
    return user_repo.update(user)


# =========================
# APPLIANCE METHODS
# =========================

def get_appliances():
    return appliance_repo.load_all()


def get_appliance(aid):
    return appliance_repo.get_by_id(aid)


def add_appliance(appliance):
    return appliance_repo.add(appliance)


def update_appliance(appliance):
    return appliance_repo.update(appliance)


def reduce_stock(appliance_id, qty):
    """Reduce stock for an appliance. Returns True if successful, False if insufficient stock."""
    appliance = get_appliance(appliance_id)
    if not appliance:
        return False

    if appliance.amount < qty:
        return False

    appliance.amount -= qty
    if appliance.amount == 0:
        appliance.available = False

    return update_appliance(appliance)


def delete_appliance(appliance):
    """Mark appliance as unavailable (soft delete)."""
    appliance.available = False
    return update_appliance(appliance)


# =========================
# CART METHODS
# =========================

def create_cart(cart):
    return cart_repo.add(cart)


def get_cart(user_id):
    for c in cart_repo.load_all():
        if str(c.user_id) == str(user_id):
            return c
    return None


def add_to_cart(user_id, appliance_id, qty=1):
    """Add item to cart. Validates stock availability."""
    if qty <= 0:
        return False

    cart = get_cart(user_id)
    appliance = get_appliance(appliance_id)

    if not cart or not appliance:
        return False

    if not appliance.available:
        return False

    # Check if total requested quantity exceeds available stock
    current_qty = cart.items.get(str(appliance_id), 0)
    total_qty = current_qty + qty

    if appliance.amount < total_qty:
        return False

    cart.items[str(appliance_id)] = total_qty
    return cart_repo.update(cart)


def remove_from_cart(user_id, appliance_id):
    cart = get_cart(user_id)
    if cart and str(appliance_id) in cart.items:
        del cart.items[str(appliance_id)]
        return cart_repo.update(cart)
    return False


def clear_cart(user_id):
    """Clear all items from user's cart."""
    cart = get_cart(user_id)
    if cart:
        cart.items = {}  # Fixed: was trying to use cart.appliance_ids
        return cart_repo.update(cart)
    return False


def get_all_carts():
    return cart_repo.load_all()


# =========================
# PURCHASE METHODS
# =========================

def create_purchase(purchase):
    return purchase_repo.add(purchase)


def get_purchases_by_user(user_id):
    return [p for p in purchase_repo.load_all() if str(p.user_id) == str(user_id)]


def get_all_purchases():
    return purchase_repo.load_all()