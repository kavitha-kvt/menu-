import streamlit as st
import pandas as pd
from datetime import datetime
from collections import Counter

st.set_page_config(page_title="Campus Cravings", page_icon="🍽️", layout="wide")

# -------------------- Sample menu data --------------------
DEFAULT_MENU = pd.DataFrame([
    {"id": 1, "name": "Onion Pizza", "category": "Pizza", "price": 60.00, "available": True, "emoji": "🍕"},
    {"id": 2, "name": "Mix Veg", "category": "Fast Food", "price": 85.10, "available": True, "emoji": "🥗"},
    {"id": 3, "name": "Noodle Soup", "category": "Noodle", "price": 50.00, "available": True, "emoji": "🍜"},
    {"id": 4, "name": "Fresh Salad", "category": "Healthy", "price": 15.00, "available": True, "emoji": "🥬"},
    {"id": 5, "name": "Makai Shorba", "category": "Soup", "price": 65.50, "available": True, "emoji": "🥣"},
    {"id": 6, "name": "Egg Corn Bowl", "category": "Fast Food", "price": 45.00, "available": True, "emoji": "🍲"},
    {"id": 7, "name": "Veg Sandwich", "category": "Fast Food", "price": 35.00, "available": True, "emoji": "🥪"},
    {"id": 8, "name": "Chocolate Dessert", "category": "Dessert", "price": 40.00, "available": True, "emoji": "🍰"},
    {"id": 9, "name": "Lemon Juice", "category": "Drinks", "price": 20.00, "available": True, "emoji": "🥤"},
])

if "menu" not in st.session_state:
    st.session_state.menu = DEFAULT_MENU.copy()
if "cart" not in st.session_state:
    st.session_state.cart = {}
if "orders" not in st.session_state:
    st.session_state.orders = []
if "next_order_id" not in st.session_state:
    st.session_state.next_order_id = 1001

menu = st.session_state.menu

# -------------------- Styling --------------------
st.markdown("""
<style>
    .main {background-color: #f7f8fa;}
    div[data-testid="stMetric"] {
        background: white; padding: 14px; border-radius: 12px;
        border: 1px solid #e8ecef;
    }
    .food-card {
        background: white; padding: 16px; border-radius: 14px;
        border: 1px solid #edf0f2; min-height: 120px;
    }
    .food-emoji {font-size: 42px;}
    .muted {color: #68737d; font-size: 0.9rem;}
    div.stButton > button {border-radius: 8px;}
</style>
""", unsafe_allow_html=True)

# -------------------- Helpers --------------------
def cart_count():
    return sum(st.session_state.cart.values())

def cart_total():
    prices = st.session_state.menu.set_index("id")["price"].to_dict()
    return sum(prices[item_id] * qty for item_id, qty in st.session_state.cart.items())

def add_to_cart(item_id):
    available = st.session_state.menu.set_index("id")["available"].to_dict()
    if available.get(item_id, False):
        st.session_state.cart[item_id] = st.session_state.cart.get(item_id, 0) + 1

def update_quantity(item_id, quantity):
    if quantity <= 0:
        st.session_state.cart.pop(item_id, None)
    else:
        st.session_state.cart[item_id] = int(quantity)

# -------------------- Sidebar navigation --------------------
st.sidebar.markdown("# 🍃 Campus Cravings")
st.sidebar.caption("Smart Canteen Management")
page = st.sidebar.radio(
    "Navigation",
    ["Food Menu", "My Cart", "Track Orders", "Dashboard", "Manage Menu"],
    label_visibility="collapsed"
)
st.sidebar.divider()
st.sidebar.metric("Items in cart", cart_count())
st.sidebar.caption("Fresh food • Easy ordering • Campus convenience")

# -------------------- Food Menu --------------------
if page == "Food Menu":
    st.title("🍽️ Campus Cravings")
    st.subheader("Find the best food")
    c1, c2 = st.columns([3, 1])
    with c1:
        search = st.text_input("Search food", placeholder="Search by food name...")
    with c2:
        categories = ["All"] + sorted(menu["category"].unique().tolist())
        category = st.selectbox("Category", categories)

    available_menu = menu[menu["available"] == True].copy()
    if search:
        available_menu = available_menu[
            available_menu["name"].str.contains(search, case=False, na=False)
        ]
    if category != "All":
        available_menu = available_menu[available_menu["category"] == category]

    if available_menu.empty:
        st.info("No available food items match your search.")
    else:
        cards = st.columns(3)
        for index, (_, item) in enumerate(available_menu.iterrows()):
            with cards[index % 3]:
                with st.container(border=True):
                    st.markdown(f"<div class='food-emoji'>{item['emoji']}</div>", unsafe_allow_html=True)
                    st.markdown(f"**{item['name']}**")
                    st.caption(item["category"])
                    st.markdown(f"### ₹{item['price']:.2f}")
                    if st.button("Add to cart", key=f"add_{item['id']}", use_container_width=True):
                        add_to_cart(int(item["id"]))
                        st.toast(f"{item['name']} added to cart")
    st.caption("Prices are shown in Indian Rupees (₹).")

# -------------------- Cart and bill --------------------
elif page == "My Cart":
    st.title("🛒 My Cart")
    if not st.session_state.cart:
        st.info("Your cart is empty. Go to Food Menu to add items.")
    else:
        current_menu = st.session_state.menu.set_index("id")
        for item_id in list(st.session_state.cart.keys()):
            if item_id not in current_menu.index or not bool(current_menu.loc[item_id, "available"]):
                st.session_state.cart.pop(item_id, None)

        if st.session_state.cart:
            for item_id, qty in list(st.session_state.cart.items()):
                item = current_menu.loc[item_id]
                left, middle, right = st.columns([4, 2, 2])
                left.write(f"**{item['emoji']} {item['name']}**")
                left.caption(f"₹{item['price']:.2f} each")
                new_qty = middle.number_input(
                    "Quantity", min_value=0, max_value=50, value=int(qty),
                    key=f"qty_{item_id}"
                )
                update_quantity(item_id, new_qty)
                right.write(f"**₹{item['price'] * new_qty:.2f}**")
            st.divider()
            subtotal = cart_total()
            discount = 0.0
            st.write(f"Subtotal: ₹{subtotal:.2f}")
            st.write(f"Discount: -₹{discount:.2f}")
            st.subheader(f"Total: ₹{subtotal - discount:.2f}")

            with st.form("checkout_form"):
                student_name = st.text_input("Student name", placeholder="Enter your name")
                student_id = st.text_input("Student ID / Roll number")
                order_type = st.radio("Order type", ["Dine In", "Pick Up"], horizontal=True)
                submitted = st.form_submit_button("Place Order", type="primary", use_container_width=True)
                if submitted:
                    if not student_name.strip() or not student_id.strip():
                        st.error("Please enter your name and student ID.")
                    elif not st.session_state.cart:
                        st.error("Your cart is empty.")
                    else:
                        order_id = st.session_state.next_order_id
                        lines = []
                        current_menu = st.session_state.menu.set_index("id")
                        for item_id, quantity in st.session_state.cart.items():
                            row = current_menu.loc[item_id]
                            lines.append({
                                "name": row["name"], "quantity": quantity,
                                "unit_price": float(row["price"]),
                                "line_total": float(row["price"]) * quantity
                            })
                        total = sum(line["line_total"] for line in lines)
                        st.session_state.orders.append({
                            "order_id": order_id,
                            "student_name": student_name.strip(),
                            "student_id": student_id.strip(),
                            "order_type": order_type,
                            "items": lines,
                            "total": total,
                            "status": "Received",
                            "created_at": datetime.now().strftime("%d-%m-%Y %I:%M %p")
                        })
                        st.session_state.next_order_id += 1
                        st.session_state.cart = {}
                        st.success(f"Order placed successfully! Your order number is #{order_id}.")
                        st.info("Open Track Orders to check the order status.")
                        st.rerun()
        else:
            st.info("Your cart is empty. Add available items from Food Menu.")

# -------------------- Order tracking --------------------
elif page == "Track Orders":
    st.title("📦 Track Orders")
    if not st.session_state.orders:
        st.info("No orders have been placed in this session yet.")
    else:
        for order in reversed(st.session_state.orders):
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                col1.markdown(f"**Order #{order['order_id']} — {order['student_name']}**")
                col1.caption(f"{order['created_at']} • {order['order_type']}")
                col2.metric("Total", f"₹{order['total']:.2f}")
                st.write(" | ".join([f"{x['name']} × {x['quantity']}" for x in order["items"]]))
                st.write(f"**Status:** {order['status']}")
                statuses = ["Received", "Preparing", "Ready for Pickup", "Completed", "Cancelled"]
                selected_status = st.selectbox(
                    "Update order status (canteen staff)",
                    statuses, index=statuses.index(order["status"]),
                    key=f"status_{order['order_id']}"
                )
                order["status"] = selected_status

# -------------------- Dashboard --------------------
elif page == "Dashboard":
    st.title("📊 Canteen Dashboard")
    orders = st.session_state.orders
    total_orders = len(orders)
    total_sales = sum(order["total"] for order in orders)
    item_counter = Counter()
    for order in orders:
        for item in order["items"]:
            item_counter[item["name"]] += item["quantity"]

    a, b, c = st.columns(3)
    a.metric("Total Orders", total_orders)
    b.metric("Total Sales", f"₹{total_sales:.2f}")
    c.metric("Food Items Sold", sum(item_counter.values()))

    st.subheader("Popular Food Items")
    if item_counter:
        popular_df = pd.DataFrame(item_counter.items(), columns=["Food Item", "Quantity Sold"])
        popular_df = popular_df.sort_values("Quantity Sold", ascending=False)
        st.bar_chart(popular_df.set_index("Food Item"))
    else:
        st.info("Popular items will appear after students place orders.")

    st.subheader("Order History")
    if orders:
        history = pd.DataFrame([{
            "Order ID": o["order_id"], "Student": o["student_name"],
            "Student ID": o["student_id"], "Date & Time": o["created_at"],
            "Order Type": o["order_type"], "Total (₹)": o["total"],
            "Status": o["status"]
        } for o in orders])
        st.dataframe(history, use_container_width=True, hide_index=True)
        st.download_button(
            "Download order history (CSV)",
            history.to_csv(index=False).encode("utf-8"),
            file_name="campus_cravings_order_history.csv",
            mime="text/csv"
        )
    else:
        st.info("No order history available yet.")

# -------------------- Manage menu / availability --------------------
elif page == "Manage Menu":
    st.title("⚙️ Manage Food Menu")
    st.caption("Canteen staff can update item availability and prices.")
    edited_menu = st.data_editor(
        st.session_state.menu,
        use_container_width=True,
        hide_index=True,
        disabled=["id", "name", "category", "emoji"],
        column_config={
            "price": st.column_config.NumberColumn("Price (₹)", min_value=0.0, format="₹%.2f"),
            "available": st.column_config.CheckboxColumn("Available")
        },
        key="menu_editor"
    )
    if st.button("Save menu changes", type="primary"):
        st.session_state.menu = edited_menu
        st.success("Menu updated.")
        st.rerun()

st.sidebar.divider()
st.sidebar.caption("Prototype: data is stored in the current Streamlit session.")
