# 🏠 Tech House – Console-Based Appliance Store

Tech House is a **console-based Python application** that simulates an online home appliance store. It allows customers to browse appliances, add them to a cart, make purchases, and allows admins to manage products and users.

The system is designed using **computational thinking**, **object-oriented programming**, and **JSON-based storage**.

---

## 📌 Features

### 👤 User Features

* Sign up & sign in
* Browse appliances
* View appliance details
* Add items to cart
* Purchase products
* View purchase history

### 🛠 Admin Features

* Add new appliances
* Edit appliances
* Remove appliances
* View all users
* Promote users to different membership plans
* Manage store data

---

## 🔐 Admin Login

To access the **Admin Panel**, use the following login details:

```
Phone: +1
Password: 1234
```

This admin account is already stored in the system and can be used to:

* Manage users
* Manage products
* Assign membership plans (Bronze, Silver, Gold)

---

## 📂 Data Storage

The project uses **JSON files** instead of a database.

Why JSON?

* Easy to read and edit
* No external software required
* Works well for small and medium projects
* Perfect for a console-based system

Each entity (Users, Appliances, Purchases, Carts, etc.) has its own **Repository**:

* `load_all()`
* `save_all()`
* `add()`
* `get_by_id()`
* `update()`

This avoids duplicated code and keeps the project clean and scalable.

---

## 🧠 Design Decisions

* **Hidden passwords** during sign in and sign up for security
* **Number-based selection** for appliances instead of long IDs
* **Enums** for categories and memberships instead of strings
* **Try-except validation** to prevent wrong input
* **Repository pattern** for data handling

These decisions improve:

* Security
* User experience
* Code quality
* System stability

---

## 🖥 How to Run

1. Install Python (3.10+ recommended)
2. Clone the repository:

   ```
   git clone <your-repo-url>
   ```
3. Navigate to the project folder
4. Run:

   ```
   python main.py
   ```

---

## 📚 Technologies Used

* Python
* PyCharm
* JSON
* W3Schools tutorials
* University lecture materials
* Texnomart (business logic reference)

---

## 🎯 Purpose

This project was created to demonstrate:

* Computational thinking
* Software design
* Python programming
* User and admin role systems
* File-based data storage
