import os
import getpass
import random
from datetime import datetime

from entities import UserStatus, User, Category, Appliance, Cart, Purchase, Memberships
from storage_service import (
    add_user, get_user_by_phonenumber, get_user, get_all_users,
    ban_user, activate_user, get_appliances, get_appliance, add_appliance,
    reduce_stock, create_cart, get_cart, add_to_cart, remove_from_cart,
    clear_cart, create_purchase, get_purchases_by_user, get_all_purchases,
    get_all_carts, update_user, update_appliance, delete_appliance
)

current_user = None


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def generate_random_id():
    return str(random.randint(10000, 99999))


# =========================
# APPLIANCES MENU (Unified Browsing & Searching)
# =========================

def appliances_menu():
    """Unified menu for browsing and searching appliances"""
    while True:
        clear()
        print("=== APPLIANCES ===\n")
        print("1. Browse All Appliances")
        print("2. Browse by Category")
        print("3. Search by Name")
        print("0. Back to Main Menu\n")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_appliances_filtered()
        elif choice == "2":
            browse_by_category()
        elif choice == "3":
            search_by_name()
        elif choice == "0":
            return
        else:
            input("Invalid option. Press Enter...")


def browse_by_category():
    """Browse appliances filtered by category"""
    while True:
        clear()
        print("=== Browse by Category ===\n")
        categories = list(Category)

        for i, cat in enumerate(categories, 1):
            print(f"{i}. {cat.value}")
        print(f"{len(categories) + 1}. Back to Appliances Menu")

        choice = input("\nChoose category: ").strip()

        if choice == str(len(categories) + 1):
            return

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(categories):
                selected_cat = categories[idx]
                show_appliances_filtered(selected_cat)
            else:
                input("Invalid category number. Press Enter...")
        except ValueError:
            input("Please enter a valid number. Press Enter...")


def search_by_name():
    """Search appliances by name/keyword"""
    clear()
    print("=== Search Appliances ===\n")
    query = input("Enter appliance name or keyword (0 to go back): ").strip().lower()

    if query == "0":
        return

    if not query:
        input("Search query cannot be empty. Press Enter...")
        return

    apps = get_appliances()
    results = [
        a for a in apps
        if a.available and a.amount > 0 and query in a.name.lower()
    ]

    display_appliances_list(
        results,
        f"Search Results for '{query}'",
        allow_add_to_cart=True
    )

    input("\nPress Enter to continue...")


def show_appliances_filtered(category_filter=None):
    """Display appliances with optional category filter"""
    apps = get_appliances()
    filtered = [a for a in apps if a.available and a.amount > 0]

    if category_filter:
        filtered = [a for a in filtered if a.category == category_filter]
        title = f"{category_filter.value} Appliances"
    else:
        title = "All Available Appliances"

    display_appliances_list(filtered, title, allow_add_to_cart=True)

    if category_filter:
        input("\nPress Enter to continue...")


def display_appliances_list(appliances, title, allow_add_to_cart=False):
    """Display a list of appliances in table format"""
    clear()
    print(f"=== {title} ===\n")

    if not appliances:
        print("No appliances available.")
        input("\nPress Enter to continue...")
        return

    print(f"{'No.':<4} {'ID':<8} {'Name':<30} {'Category':<18} {'Price':<12} {'Stock':<6}")
    print("-" * 90)

    for idx, app in enumerate(appliances, 1):
        print(f"{idx:<4} {str(app.id)[:7]:<8} {app.name:<30} "
              f"{app.category.value:<18} {app.price:<11.2f} UZS {app.amount:<6}")

    if allow_add_to_cart and current_user and current_user.status != UserStatus.ADMIN:
        print("\n" + "=" * 50)
        print("ACTIONS:")
        print("  • Enter item number to add to cart")
        print("  • Enter '0' to go back")
        print("=" * 50)

        choice = input("\nEnter your choice: ").strip()

        if choice == "0":
            return

        try:
            item_num = int(choice)
            if 1 <= item_num <= len(appliances):
                selected_app = appliances[item_num - 1]

                # Get quantity
                qty_input = input(f"How many '{selected_app.name}'? (Default: 1): ").strip()
                qty = 1

                if qty_input:
                    try:
                        qty = int(qty_input)
                        if qty <= 0:
                            print("\n✗ Quantity must be positive!")
                            input("Press Enter...")
                            return
                        if qty > selected_app.amount:
                            print(f"\n✗ Only {selected_app.amount} available in stock!")
                            input("Press Enter...")
                            return
                    except ValueError:
                        print("\n✗ Invalid quantity!")
                        input("Press Enter...")
                        return

                if add_to_cart(current_user.id, str(selected_app.id), qty):
                    print(f"\n✓ {qty}x '{selected_app.name}' added to cart!")
                else:
                    print("\n✗ Could not add item (insufficient stock or item unavailable)")
            else:
                print("\n✗ Invalid item number")
        except ValueError:
            print("\n✗ Please enter a valid number")

        input("\nPress Enter to continue...")


# =========================
# PROMOTIONS & MEMBERSHIP INFO
# =========================

def view_promotions():
    clear()
    print("=== PROMOTIONS & MEMBERSHIP PACKAGES ===\n")
    print("Upgrade your membership to enjoy exclusive benefits!\n")

    memberships = [
        ("Bronze (Default)",
         ["• Basic points on purchases", "• Standard discounts"]),
        ("Silver",
         ["• Higher points accumulation", "• Priority customer support", "• Better discounts"]),
        ("Gold",
         ["• Highest points", "• FREE delivery on all orders", "• Exclusive offers"]),
        ("Business",
         ["• Bulk purchase discounts", "• Special pricing", "• Dedicated account manager"])
    ]

    for i, (name, benefits) in enumerate(memberships, 1):
        print(f"{i}. {name}")
        for benefit in benefits:
            print(f"   {benefit}")
        print()

    if current_user:
        print(f"Your current membership: {current_user.membership.value}\n")

    print("Contact support to upgrade your membership!")
    input("\nPress Enter to return...")


def contact_support():
    clear()
    print("=== CONTACT SUPPORT ===\n")
    print("We are here to help you!\n")
    print("Phone: +998939110441")
    print("Email: yusanjiy@gmail.com")
    print("Live Chat: Available 9 AM - 9 PM")
    print("\nStore Locations:")
    print("   • Yashnabad district ")
    print("   • PDP University ")
    print("\nOur team will respond within 24 hours.\n")
    input("Press Enter to return...")


# =========================
# CART & CHECKOUT
# =========================

def view_cart():
    while True:
        clear()
        cart = get_cart(current_user.id)

        if not cart or not cart.items:
            print("=== Your Cart is Empty ===\n")
            input("Press Enter to go back...")
            return

        total = 0.0
        print("=== Your Cart ===\n")
        print(f"{'#':<3} {'ID':<8} {'Name':<30} {'Qty':<5} {'Price':<10} {'Total':<10}")
        print("-" * 76)

        items_list = list(cart.items.items())
        valid_items = []

        for idx, (appliance_id, qty) in enumerate(items_list, 1):
            app = get_appliance(appliance_id)
            if app:
                item_total = app.price * qty
                print(f"{idx:<3} {str(app.id)[:7]:<8} {app.name[:28]:<30} {qty:<5} "
                      f"{app.price:<9.2f}UZS {item_total:.2f}UZS")
                total += item_total
                valid_items.append((appliance_id, qty, app))

        free_delivery = current_user.membership == Memberships.GOLD
        delivery_fee = 0 if free_delivery else 15.00
        final_total = total + delivery_fee

        print(f"\n{'Subtotal:':<19} {total:.2f}UZS")
        if free_delivery:
            print("Delivery:          FREE (Gold Member Benefit!)")
        else:
            print(f"{'Delivery Fee:':<19} {delivery_fee:.2f}")
        print("-" * 76)
        print(f"{'TOTAL:':<19} {final_total:.2f}UZS\n")

        print("ACTIONS:")
        print("1. Checkout")
        print("2. Remove Item")
        print("3. Clear Cart")
        print("0. Back to Main Menu")

        choice = input("\nChoose: ").strip()

        if choice == "1":
            checkout(final_total, free_delivery, valid_items)
            return
        elif choice == "2":
            remove_item_from_cart(items_list)
        elif choice == "3":
            if clear_cart(current_user.id):
                print("✓ Cart cleared!")
            else:
                print("✗ Failed to clear cart")
            input("Press Enter...")
        elif choice == "0":
            return
        else:
            input("Invalid option. Press Enter...")


def remove_item_from_cart(items_list):
    """Remove a specific item from the cart"""
    try:
        num = input("Enter item number to remove: ").strip()
        idx = int(num) - 1

        if 0 <= idx < len(items_list):
            appliance_id, _ = items_list[idx]
            if remove_from_cart(current_user.id, appliance_id):
                app = get_appliance(appliance_id)
                print(f"✓ Removed: {app.name if app else 'Item'}")
            else:
                print("✗ Failed to remove item")
        else:
            print("✗ Invalid item number")
    except ValueError:
        print("✗ Please enter a valid number")

    input("Press Enter...")


def checkout(final_total, free_delivery, valid_items):
    """Process checkout with stock validation"""
    clear()
    print("=== Checkout ===\n")
    print(f"Total Amount: UZS{final_total:.2f}UZS")

    if free_delivery:
        print("✓ Free Delivery (Gold Member Benefit)")

    print("\nChoose delivery method:")
    print("1. Home Delivery")
    print("2. Store Pickup (Free)")

    method = input("\nChoose (1 or 2): ").strip()
    delivery_method = "Store Pickup" if method == "2" else "Home Delivery"

    # Validate stock availability for all items
    for appliance_id, qty, app in valid_items:
        if app.amount < qty:
            print(f"\n✗ Insufficient stock for '{app.name}' (Available: {app.amount}, Requested: {qty})")
            input("Press Enter...")
            return

    # Reduce stock for all items
    items_to_purchase = {}
    failed_items = []

    for appliance_id, qty, app in valid_items:
        if reduce_stock(appliance_id, qty):
            items_to_purchase[appliance_id] = qty
        else:
            failed_items.append(app.name)

    if failed_items:
        print(f"\n✗ Failed to process: {', '.join(failed_items)}")
        input("Press Enter...")
        return

    if not items_to_purchase:
        print("\n✗ No items could be purchased")
        input("Press Enter...")
        return

    # Adjust final total if pickup selected (remove delivery fee)
    if method == "2" and not free_delivery:
        final_total -= 15.00

    # Create purchase record
    purchase = Purchase(
        id=generate_random_id(),
        user_id=current_user.id,
        items=items_to_purchase,
        total_amount=final_total,
        delivery_method=delivery_method
    )

    if not create_purchase(purchase):
        print("\n✗ Failed to create purchase record")
        input("Press Enter...")
        return

    clear_cart(current_user.id)

    # Show confirmation
    clear()
    print("=== ORDER CONFIRMED! ===\n")
    print(f"Order ID: {purchase.id}")
    print(f"Items Purchased: {sum(items_to_purchase.values())}")
    print(f"Total Paid: {final_total:.2f}UZS")
    print(f"Delivery Method: {delivery_method}")

    if delivery_method == "Store Pickup":
        print("\n✓ Ready for pickup in 2 hours!")
    else:
        print("\n✓ Expected delivery: 2-3 business days")

    print("\nThank you for shopping with Tech House!")
    input("\nPress Enter to continue...")


# =========================
# PURCHASE HISTORY
# =========================

def view_purchase_history():
    clear()
    purchases = get_purchases_by_user(current_user.id)

    if not purchases:
        print("=== No Purchase History ===\n")
    else:
        print("=== Your Purchase History ===\n")

        for idx, purchase in enumerate(purchases, 1):
            items_list = []
            for appliance_id, qty in purchase.items.items():
                app = get_appliance(appliance_id)
                if app:
                    items_list.append(f"{app.name} (x{qty})")

            print(f"{idx}. Order #{purchase.id}")
            print(f"   Date: {purchase.created_at.strftime('%Y-%m-%d %H:%M')}")
            print(f"   Items: {', '.join(items_list[:3])}")
            if len(items_list) > 3:
                print(f"         +{len(items_list) - 3} more items")
            print(f"   Total: {purchase.total_amount:.2f} UZS")
            print(f"   Delivery: {purchase.delivery_method}")
            print()

    input("Press Enter to return...")


# =========================
# ADMIN FUNCTIONS
# =========================

def admin_menu():
    while True:
        clear()
        print("=== ADMIN PANEL ===\n")
        print(f"Logged in as: {current_user.first_name} {current_user.last_name}\n")
        print("1. Manage Users")
        print("2. Manage Appliances")
        print("3. View All Purchases")
        print("4. View System Statistics")
        print("0. Logout\n")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            manage_users()
        elif choice == "2":
            manage_appliances()
        elif choice == "3":
            view_all_purchases()
        elif choice == "4":
            view_system_statistics()
        elif choice == "0":
            return
        else:
            input("Invalid option. Press Enter...")


def manage_users():
    while True:
        clear()
        print("=== MANAGE USERS ===\n")
        users = get_all_users()

        print(f"{'No.':<4} {'ID':<8} {'Name':<25} {'Phone':<15} {'Status':<12} {'Membership':<12}")
        print("-" * 80)

        for idx, user in enumerate(users, 1):
            status_icon = "✓" if user.status == UserStatus.ACTIVE else "✗" if user.status == UserStatus.BANNED else "🛡️"
            full_name = f"{user.first_name} {user.last_name}"
            print(f"{idx:<4} {str(user.id)[:7]:<8} {full_name[:24]:<25} "
                  f"{user.phone:<15} {status_icon} {user.status.value:<10} {user.membership.value:<12}")

        print("\nACTIONS:")
        print("1. Ban User")
        print("2. Activate User")
        print("3. Delete User")
        print("4. Upgrade/Downgrade Membership")
        print("0. Back to Admin Menu")

        choice = input("\nChoose: ").strip()

        if choice == "0":
            return
        elif choice == "1":
            ban_user_action(users)
        elif choice == "2":
            activate_user_action(users)
        elif choice == "3":
            delete_user_action(users)
        elif choice == "4":
            change_membership_action(users)
        else:
            input("Invalid option. Press Enter...")


def ban_user_action(users):
    try:
        num = int(input("Enter user number to ban: ").strip())
        if 1 <= num <= len(users):
            user = users[num - 1]
            if user.status != UserStatus.ADMIN:
                if ban_user(user.id):
                    print(f"✓ User {user.first_name} {user.last_name} has been banned")
                else:
                    print("✗ Failed to ban user")
            else:
                print("✗ Cannot ban an admin user!")
        else:
            print("✗ Invalid user number")
    except ValueError:
        print("✗ Please enter a valid number")
    input("Press Enter...")


def activate_user_action(users):
    try:
        num = int(input("Enter user number to activate: ").strip())
        if 1 <= num <= len(users):
            user = users[num - 1]
            if activate_user(user.id):
                print(f"✓ User {user.first_name} {user.last_name} has been activated")
            else:
                print("✗ Failed to activate user")
        else:
            print("✗ Invalid user number")
    except ValueError:
        print("✗ Please enter a valid number")
    input("Press Enter...")


def delete_user_action(users):
    try:
        num = int(input("Enter user number to delete: ").strip())
        if 1 <= num <= len(users):
            user = users[num - 1]
            if user.status != UserStatus.ADMIN:
                confirm = input(
                    f"Are you sure you want to delete {user.first_name} {user.last_name}? (y/n): "
                ).strip().lower()

                if confirm == 'y':
                    if ban_user(user.id):
                        print(f"✓ User {user.first_name} {user.last_name} has been deleted")
                    else:
                        print("✗ Failed to delete user")
            else:
                print("✗ Cannot delete an admin user!")
        else:
            print("✗ Invalid user number")
    except ValueError:
        print("✗ Please enter a valid number")
    input("Press Enter...")


def change_membership_action(users):
    try:
        num = int(input("Enter user number to change membership: ").strip())
        if 1 <= num <= len(users):
            user = users[num - 1]

            print("\nAvailable Memberships:")
            for i, membership in enumerate(Memberships, 1):
                print(f"{i}. {membership.value}")

            choice = int(input("\nChoose new membership: ").strip())
            if 1 <= choice <= len(Memberships):
                new_membership = list(Memberships)[choice - 1]
                user.membership = new_membership
                if update_user(user):
                    print(f"✓ Membership changed to {new_membership.value}")
                else:
                    print("✗ Failed to update membership")
            else:
                print("✗ Invalid membership choice")
        else:
            print("✗ Invalid user number")
    except ValueError:
        print("✗ Please enter a valid number")
    input("Press Enter...")


def manage_appliances():
    while True:
        clear()
        print("=== MANAGE APPLIANCES ===\n")
        appliances = get_appliances()

        print(f"{'No.':<4} {'ID':<8} {'Name':<25} {'Category':<15} {'Price':<10} {'Stock':<8} {'Status':<10}")
        print("-" * 85)

        for idx, app in enumerate(appliances, 1):
            status = "Available" if app.available and app.amount > 0 else "Out of Stock"
            status_icon = "✓" if app.available else "✗"
            print(f"{idx:<4} {str(app.id)[:7]:<8} {app.name[:22]:<25} {app.category.value[:14]:<15} "
                  f"{app.price:<9.2f}UZS {app.amount:<8} {status_icon} {status:<10}")

        print("\nACTIONS:")
        print("1. Add New Appliance")
        print("2. Edit Appliance")
        print("3. Delete Appliance")
        print("4. Restock Appliance")
        print("0. Back to Admin Menu")

        choice = input("\nChoose: ").strip()

        if choice == "0":
            return
        elif choice == "1":
            add_new_appliance()
        elif choice == "2":
            edit_appliance(appliances)
        elif choice == "3":
            delete_appliance_action(appliances)
        elif choice == "4":
            restock_appliance(appliances)
        else:
            input("Invalid option. Press Enter...")


def add_new_appliance():
    clear()
    print("=== ADD NEW APPLIANCE ===\n")

    name = input("Appliance Name: ").strip()
    if not name:
        print("✗ Name cannot be empty!")
        input("Press Enter...")
        return

    try:
        price = float(input("Price (UZS): ").strip())
        if price <= 0:
            print("✗ Price must be positive!")
            input("Press Enter...")
            return
    except ValueError:
        print("✗ Invalid price!")
        input("Press Enter...")
        return

    print("\nCategories:")
    for i, category in enumerate(Category, 1):
        print(f"{i}. {category.value}")

    try:
        cat_choice = int(input("\nChoose category: ").strip())
        if 1 <= cat_choice <= len(Category):
            category = list(Category)[cat_choice - 1]
        else:
            print("✗ Invalid category choice!")
            input("Press Enter...")
            return
    except ValueError:
        print("✗ Invalid choice!")
        input("Press Enter...")
        return

    description = input("Description: ").strip()

    try:
        amount = int(input("Initial Stock Amount: ").strip())
        if amount < 0:
            print("✗ Stock cannot be negative!")
            input("Press Enter...")
            return
    except ValueError:
        print("✗ Invalid stock amount!")
        input("Press Enter...")
        return

    new_appliance = Appliance(
        id=generate_random_id(),
        name=name,
        price=price,
        category=category,
        description=description,
        amount=amount
    )

    if add_appliance(new_appliance):
        print(f"\n✓ Appliance '{name}' added successfully!")
    else:
        print("\n✗ Failed to add appliance")
    input("Press Enter...")


def edit_appliance(appliances):
    try:
        num = int(input("Enter appliance number to edit: ").strip())
        if 1 <= num <= len(appliances):
            appliance = appliances[num - 1]

            clear()
            print(f"=== EDIT APPLIANCE: {appliance.name} ===\n")
            print(f"1. Name: {appliance.name}")
            print(f"2. Price: {appliance.price:.2f}UZS")
            print(f"3. Category: {appliance.category.value}")
            print(f"4. Description: {appliance.description[:50]}...")
            print(f"5. Stock: {appliance.amount}")
            print(f"6. Available: {'Yes' if appliance.available else 'No'}")
            print("0. Cancel")

            choice = input("\nChoose field to edit: ").strip()

            if choice == "1":
                new_name = input(f"New name [{appliance.name}]: ").strip()
                if new_name:
                    appliance.name = new_name
            elif choice == "2":
                try:
                    new_price = float(input(f"New price [{appliance.price:.2f} UZS]: ").strip())
                    if new_price > 0:
                        appliance.price = new_price
                    else:
                        print("✗ Price must be positive!")
                except ValueError:
                    print("✗ Invalid price!")
            elif choice == "3":
                print("\nCategories:")
                for i, category in enumerate(Category, 1):
                    print(f"{i}. {category.value}")
                try:
                    cat_choice = int(input("\nChoose new category: ").strip())
                    if 1 <= cat_choice <= len(Category):
                        appliance.category = list(Category)[cat_choice - 1]
                except ValueError:
                    print("✗ Invalid choice!")
            elif choice == "4":
                new_desc = input(f"New description: ").strip()
                if new_desc:
                    appliance.description = new_desc
            elif choice == "5":
                try:
                    new_stock = int(input(f"New stock amount [{appliance.amount}]: ").strip())
                    if new_stock >= 0:
                        appliance.amount = new_stock
                        appliance.available = new_stock > 0
                    else:
                        print("✗ Stock cannot be negative!")
                except ValueError:
                    print("✗ Invalid stock amount!")
            elif choice == "6":
                appliance.available = not appliance.available
            elif choice == "0":
                return

            if update_appliance(appliance):
                print(f"\n✓ Appliance '{appliance.name}' updated successfully!")
            else:
                print("\n✗ Failed to update appliance")
        else:
            print("✗ Invalid appliance number")
    except ValueError:
        print("✗ Please enter a valid number")
    input("Press Enter...")


def delete_appliance_action(appliances):
    try:
        num = int(input("Enter appliance number to delete: ").strip())
        if 1 <= num <= len(appliances):
            appliance = appliances[num - 1]
            confirm = input(f"Are you sure you want to delete '{appliance.name}'? (y/n): ").strip().lower()

            if confirm == 'y':
                if delete_appliance(appliance):
                    print(f"✓ Appliance '{appliance.name}' deleted successfully!")
                else:
                    print("✗ Failed to delete appliance")
        else:
            print("✗ Invalid appliance number")
    except ValueError:
        print("✗ Please enter a valid number")
    input("Press Enter...")


def restock_appliance(appliances):
    """Restock an appliance with additional inventory"""
    try:
        num = int(input("Enter appliance number to restock: ").strip())
        if 1 <= num <= len(appliances):
            appliance = appliances[num - 1]

            print(f"\nCurrent stock: {appliance.amount}")
            try:
                add_amount = int(input("Amount to add: ").strip())
                if add_amount > 0:
                    appliance.amount += add_amount  # Fixed: increment existing amount
                    appliance.available = True  # Mark as available when restocking

                    if update_appliance(appliance):
                        print(f"✓ Added {add_amount} units. New stock: {appliance.amount}")
                    else:
                        print("✗ Failed to restock")
                else:
                    print("✗ Amount must be positive!")
            except ValueError:
                print("✗ Invalid amount!")
        else:
            print("✗ Invalid appliance number")
    except ValueError:
        print("✗ Please enter a valid number")
    input("Press Enter...")


def view_all_purchases():
    clear()
    print("=== ALL PURCHASES ===\n")
    purchases = get_all_purchases()

    if not purchases:
        print("No purchases found.")
    else:
        purchases.sort(key=lambda x: x.created_at, reverse=True)

        total_revenue = 0
        print(f"{'Order ID':<12} {'Customer':<20} {'Date':<20} {'Items':<8} {'Total':<12} {'Delivery':<15}")
        print("-" * 90)

        for purchase in purchases[:20]:
            user = get_user(purchase.user_id)
            customer_name = f"{user.first_name} {user.last_name[0]}." if user else "Unknown"
            items_count = sum(purchase.items.values())

            total_revenue += purchase.total_amount

            print(f"{purchase.id[:8]:<12} {customer_name[:19]:<20} "
                  f"{purchase.created_at.strftime('%Y-%m-%d %H:%M'):<20} "
                  f"{items_count:<8} {purchase.total_amount:<11.2f}UZS {purchase.delivery_method[:14]:<15}")

        print("-" * 90)
        print(f"\nTotal Revenue: {total_revenue:.2f} UZS")
        print(f"Total Orders: {len(purchases)}")

    input("\nPress Enter to return...")


def view_system_statistics():
    clear()
    print("=== SYSTEM STATISTICS ===\n")

    users = get_all_users()
    appliances = get_appliances()
    purchases = get_all_purchases()
    carts = get_all_carts()

    # User statistics
    active_users = len([u for u in users if u.status == UserStatus.ACTIVE])
    banned_users = len([u for u in users if u.status == UserStatus.BANNED])
    admin_users = len([u for u in users if u.status == UserStatus.ADMIN])

    # Appliance statistics
    available_appliances = len([a for a in appliances if a.available and a.amount > 0])
    out_of_stock = len([a for a in appliances if not a.available or a.amount == 0])

    # Purchase statistics
    total_revenue = sum(p.total_amount for p in purchases)
    total_items_sold = sum(sum(p.items.values()) for p in purchases)

    # Cart statistics
    active_carts = len([c for c in carts if c.items])

    print("USERS:")
    print(f"  • Total Users: {len(users)}")
    print(f"  • Active Users: {active_users}")
    print(f"  • Banned Users: {banned_users}")
    print(f"  • Admin Users: {admin_users}")

    print("\nINVENTORY:")
    print(f"  • Total Appliances: {len(appliances)}")
    print(f"  • Available: {available_appliances}")
    print(f"  • Out of Stock: {out_of_stock}")

    print("\nSALES:")
    print(f"  • Total Orders: {len(purchases)}")
    print(f"  • Items Sold: {total_items_sold}")
    print(f"  • Total Revenue: {total_revenue:.2f} UZS")

    print("\nCARTS:")
    print(f"  • Active Carts: {active_carts}")

    input("\nPress Enter to return...")


# =========================
# MAIN MENU
# =========================

def main_menu():
    while True:
        clear()
        global current_user
        print(f"=== TECH HOUSE - Welcome {current_user.first_name}! ===\n")

        menu_options = [
            "1. Browse & Search Appliances",
            "2. View Cart",
            "3. Promotions & Membership",
            "4. Purchase History",
            "5. Contact Support",
            "0. Logout"
        ]

        for option in menu_options:
            print(option)
        print()

        choice = input("Choose an option: ").strip()

        if choice == "1":
            appliances_menu()
        elif choice == "2":
            view_cart()
        elif choice == "3":
            view_promotions()
        elif choice == "4":
            view_purchase_history()
        elif choice == "5":
            contact_support()
        elif choice == "0":
            # global current_user
            current_user = None
            print("✓ Logged out successfully")
            input("Press Enter...")
            return
        else:
            input("Invalid option. Press Enter...")


# =========================
# AUTHENTICATION FUNCTIONS
# =========================

def sign_in():
    global current_user
    clear()
    print("=== Sign In ===\n")

    phone = input("Phone: ").strip()
    pwd = getpass.getpass("Password: ")

    user = get_user_by_phonenumber(phone)

    if not user or user.password != pwd:
        print("✗ Invalid credentials")
        input("Press Enter...")
        return

    if user.status == UserStatus.BANNED:
        print("✗ Account is banned")
        input("Press Enter...")
        return

    current_user = user
    print(f"✓ Welcome back, {current_user.first_name}!")

    if current_user.status == UserStatus.ADMIN:
        input("Admin access granted. Press Enter...")
        admin_menu()
    else:
        input("Press Enter to continue...")
        main_menu()


def sign_up():
    global current_user
    clear()
    print("=== Sign Up ===\n")

    fn = input("First name: ").strip()
    if not fn:
        print("✗ First name cannot be empty")
        input("Press Enter...")
        return

    ln = input("Last name: ").strip()
    if not ln:
        print("✗ Last name cannot be empty")
        input("Press Enter...")
        return

    phone = input("Phone: ").strip()
    if not phone:
        print("✗ Phone cannot be empty")
        input("Press Enter...")
        return

    if get_user_by_phonenumber(phone):
        print("✗ Phone number already registered")
        input("Press Enter...")
        return

    p1 = getpass.getpass("Password: ")
    p2 = getpass.getpass("Confirm Password: ")

    if p1 != p2:
        print("✗ Passwords don't match")
        input("Press Enter...")
        return

    if len(p1) < 4:
        print("✗ Password must be at least 4 characters")
        input("Press Enter...")
        return

    # Create new user
    new_user = User(
        id=generate_random_id(),
        first_name=fn,
        last_name=ln,
        phone=phone,
        password=p1
    )

    if not add_user(new_user):
        print("✗ Failed to create user")
        input("Press Enter...")
        return

    if not create_cart(Cart(generate_random_id(), new_user.id)):
        print("⚠ Warning: Failed to create cart")

    current_user = new_user

    print("✓ Registration successful!")
    input("Press Enter to continue...")
    main_menu()


def start_app():
    """Initialize app and create default admin if needed"""
    users = get_all_users()

    if not users:
        admin_user = User(
            id="admin001",
            first_name="Admin",
            last_name="User",
            phone="0000000000",
            password="admin123"
        )
        admin_user.status = UserStatus.ADMIN
        admin_user.membership = Memberships.GOLD
        add_user(admin_user)
        print("✓ Default admin user created")
        print("  Phone: 0000000000")
        print("  Password: admin123")
        input("\nPress Enter to continue...")

    while True:
        clear()
        print("=== TECH HOUSE - Home Appliance Store ===\n")
        print("1. Sign In")
        print("2. Sign Up")
        print("0. Exit")

        ch = input("\nChoose: ").strip()

        if ch == "1":
            sign_in()
        elif ch == "2":
            sign_up()
        elif ch == "0":
            print("\nThank you for visiting Tech House!")
            exit()
        else:
            input("Invalid option. Press Enter...")


# =========================
# MAIN EXECUTION
# =========================

if __name__ == "__main__":
    start_app()