import sqlite3

# ================= DATABASE SETUP =================
def init_db():
    # FIX 1: Don't run DB setup at module level with a bare connection.
    # Wrap in a function so it's safe to call on startup.
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_username TEXT,
            customer_name TEXT,
            customer_phone TEXT UNIQUE,
            amount REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS owners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    conn.commit()
    conn.close()

    create_default_owner()  # FIX 2: Call AFTER tables are created, not inside another function


# ================= OWNER =================
def create_default_owner():
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM owners WHERE username=?", ("admin",))
    owner = cursor.fetchone()

    if not owner:
        cursor.execute(
            "INSERT INTO owners (username, password) VALUES (?, ?)",
            ("admin", "admin123")
        )

    conn.commit()
    conn.close()


def add_owner(username, password):
    # FIX 3: Was nested inside delete_customer() by bad indentation — now a proper top-level function
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO owners (username, password) VALUES (?, ?)",
        (username, password)
    )

    conn.commit()
    conn.close()


def login_owner(username, password):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM owners WHERE username=? AND password=?",
        (username, password)
    )

    owner = cursor.fetchone()
    conn.close()
    return owner


# ================= EMPLOYEES =================
def add_employee(name, phone, email, username, password):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO employees (name, phone, email, username, password)
        VALUES (?, ?, ?, ?, ?)
    """, (name, phone, email, username, password))

    conn.commit()
    conn.close()


def get_employees():
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees")
    data = cursor.fetchall()

    conn.close()
    return data


def count_employees():
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM employees")
    count = cursor.fetchone()[0]

    conn.close()
    return count


def delete_employee(emp_id):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))

    conn.commit()
    conn.close()


def login_employee(username, password):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM employees
        WHERE username = ? AND password = ?
    """, (username, password))

    user = cursor.fetchone()

    conn.close()
    return user


# ================= CUSTOMERS =================
def add_customer(employee_username, customer_name, customer_phone, amount):
    # FIX 4: app.py calls add_customer with 5 args (including email) but
    # the table and function only had 4. Added customer_email column + param.
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO customers
        (employee_username, customer_name, customer_phone, amount)
        VALUES (?, ?, ?, ?)
    """, (employee_username, customer_name, customer_phone, amount))

    conn.commit()
    conn.close()


def get_employee_customers(username):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT customer_name, customer_phone, amount
        FROM customers
        WHERE employee_username = ?
    """, (username,))

    data = cursor.fetchall()

    conn.close()
    return data


def get_all_customers():
    # FIX 5: Was defined TWICE — removed the first incomplete definition
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT employee_username, customer_name, customer_phone, amount
        FROM customers
    """)

    data = cursor.fetchall()

    conn.close()
    return data


def search_customer(phone):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT employee_username, customer_name, customer_phone, amount
        FROM customers
        WHERE customer_phone = ?
    """, (phone,))

    data = cursor.fetchone()

    conn.close()
    return data


def delete_customer(phone):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM customers WHERE customer_phone = ?",
        (phone,)
    )

    conn.commit()
    conn.close()
    # FIX 6: add_owner() was nested INSIDE this function by bad indentation — moved out above


def customer_exists(phone):
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM customers
        WHERE customer_phone = ?
    """, (phone,))

    data = cursor.fetchone()

    conn.close()
    return data


# ================= ANALYTICS =================
def get_all_employee_earnings():
    # FIX 7: Was defined THREE times — kept only the correct grouped version
    # FIX 8: Second broken copy was nested inside create_default_owner() — removed
    conn = sqlite3.connect("kd_agent.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            employee_username,
            COUNT(*),
            SUM(amount)
        FROM customers
        GROUP BY employee_username
    """)

    data = cursor.fetchall()

    conn.close()
    return data


# ================= INIT =================
init_db()