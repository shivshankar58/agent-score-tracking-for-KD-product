import streamlit as st

from database import (
    login_employee,
    add_customer,
    get_employee_customers,
    search_customer,
    customer_exists,
    delete_customer,
    get_all_employee_earnings,
    add_employee,
    get_employees,
    delete_employee,
    count_employees,
    get_all_customers,
)

# ================= SESSION =================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

st.set_page_config(
    page_title="KD Agent App",
    layout="wide"
)

st.title("KD Agent App")

role = st.selectbox("Login As", ["Owner", "Employee"])

# ================= OWNER =================
if role == "Owner":

    owner_username = st.text_input("Owner Username", key="owner_login_user")
    owner_password = st.text_input("Owner Password", type="password", key="owner_login_pass")

    # FIX 1: Use a login button + flag instead of st.stop() blocking everything
    if owner_username == "admin" and owner_password == "admin123":

        st.header("Owner Dashboard")

        # --- Dashboard ---
        st.subheader("📊 Dashboard")
        total = count_employees()
        st.metric("Total Employees", total)

        # --- Employee List ---
        st.subheader("Employee List")
        employees = get_employees()

        for emp in employees:
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(emp)
            with col2:
                if st.button("Delete", key=f"del_{emp[0]}"):
                    delete_employee(emp[0])
                    st.rerun()

        st.divider()

        # --- Search Customer ---
        st.subheader("🔍 Search Customer")
        search_phone = st.text_input("Enter Customer Phone Number", key="search_phone")

        if st.button("Search Customer"):
            customer = search_customer(search_phone)
            if customer:
                st.success("Customer Found")
                st.write(customer)
            else:
                st.error("Customer Not Found")

        st.divider()

        # --- Delete Customer ---
        st.subheader("🗑 Delete Customer")
        delete_phone = st.text_input("Customer Phone Number To Delete", key="delete_phone")

        if st.button("Delete Customer"):
            customer = search_customer(delete_phone)
            if customer:
                delete_customer(delete_phone)
                st.success("Customer Deleted Successfully")
                st.rerun()
            else:
                st.error("Customer Not Found")

        st.divider()

        # --- All Customers ---
        st.subheader("📋 All Customers")
        customers = get_all_customers()

        for c in customers:
            st.write(c)

        st.divider()

        # --- Company Analytics ---
        st.subheader("💰 Company Analytics")
        total_sales = sum(c[3] for c in customers)
        total_commission = total_sales * 0.10
        net_profit = total_sales - total_commission

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Sales", total_sales)
        col2.metric("Commission Paid", total_commission)
        col3.metric("Net Profit", net_profit)

        st.divider()

        # --- Employee Leaderboard ---
        st.subheader("🏆 Employee Leaderboard")
        employees_data = get_all_employee_earnings()

        if employees_data:  # FIX 2: proper empty check instead of for...else
            ranked = sorted(employees_data, key=lambda x: x[1], reverse=True)
            for i, emp in enumerate(ranked, start=1):
                username = emp[0]
                emp_sales = emp[1]
                commission = emp_sales * 0.10
                st.write(
                    f"{i}. {username} | "
                    f"Sales: ₹{emp_sales} | "
                    f"Earnings: ₹{commission}"
                )
        else:
            st.info("No employee sales available yet.")

        st.divider()

        # --- Add Employee ---
        st.subheader("Add Employee")

        employee_name = st.text_input("Employee Name", key="owner_name")
        phone_number = st.text_input("Phone Number", key="owner_phone")
        email = st.text_input("Email", key="owner_email")
        new_username = st.text_input("Username", key="owner_username")
        new_password = st.text_input("Password", type="password", key="owner_password")

        if st.button("Save Employee", key="save_employee"):
            add_employee(employee_name, phone_number, email, new_username, new_password)
            st.success("Employee Saved Successfully")
            st.rerun()

    else:
        st.warning("Please enter correct Owner credentials to continue.")

# ================= EMPLOYEE =================
elif role == "Employee":

    st.header("Employee Login")

    emp_username = st.text_input("Username", key="emp_login_user")
    emp_password = st.text_input("Password", type="password", key="emp_login_pass")

    if st.button("Login", key="emp_login_btn"):
        employee = login_employee(emp_username, emp_password)
        if employee:
            st.session_state.logged_in = True
            st.session_state.user = employee
            st.rerun()
        else:
            st.error("Invalid username or password.")

    if st.session_state.logged_in and st.session_state.user:

        user = st.session_state.user
        st.success(f"Welcome, {user[1]}!")

        st.divider()
        st.subheader("➕ Add Customer")

        cust_name = st.text_input("Customer Name", key="cust_name")
        cust_phone = st.text_input("Customer Phone", key="cust_phone")
        cust_email = st.text_input("Customer Email", key="cust_email")
        cust_amount = st.number_input("Sale Amount (₹)", min_value=0.0, key="cust_amount")

        if st.button("Add Customer", key="add_cust_btn"):
            if customer_exists(cust_phone):
                st.warning("Customer with this phone already exists.")
            else:
                add_customer(user[0], cust_name, cust_phone, cust_email, cust_amount)
                st.success("Customer Added Successfully!")
                st.rerun()

        st.divider()
        st.subheader("📋 My Customers")

        my_customers = get_employee_customers(user[0])
        if my_customers:
            for c in my_customers:
                st.write(c)
        else:
            st.info("No customers added yet.")