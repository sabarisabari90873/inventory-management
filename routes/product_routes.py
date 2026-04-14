from flask import Blueprint, render_template, request, session,redirect
from db import get_db

product_bp = Blueprint("product", __name__)

# 🔹 Show products + add to cart
@product_bp.route("/place_order", methods=["GET", "POST"])
def place_order():
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "GET":
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template("place_order.html", products=products)

    if request.method == "POST":
        product_id = int(request.form["product_id"])
        quantity = int(request.form["quantity"])

        if quantity <= 0:
            return "Invalid quantity!"

        if "cart" not in session:
            session["cart"] = []

        session["cart"].append({
            "product_id": product_id,
            "quantity": quantity
        })

        session.modified = True

        return redirect("/cart")
@product_bp.route("/checkout", methods=["POST"])
def checkout():
    cart = session.get("cart", [])

    if not cart:
        return "Cart is empty!"

    conn = get_db()
    cursor = conn.cursor()

    try:
        conn.start_transaction()

        user_id = 1
        total_amount = 0

        # 🔹 Calculate total & validate
        for item in cart:
            cursor.execute(
                "SELECT price, quantity_in_stock FROM products WHERE id=%s",
                (item["product_id"],)
            )

            result = cursor.fetchone()

            if not result:
                conn.rollback()
                return "Product not found!"

            price, stock = result

            if item["quantity"] <= 0:
                conn.rollback()
                return "Invalid quantity!"

            if item["quantity"] > stock:
                conn.rollback()
                return "Not enough stock!"

            total_amount += price * item["quantity"]

        # 🔹 Insert order
        cursor.execute(
            "INSERT INTO orders (user_id, total_amount, status) VALUES (%s, %s, %s)",
            (user_id, total_amount, "pending")
        )

        order_id = cursor.lastrowid

        # 🔹 Insert items + update stock
        for item in cart:
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s, %s, %s)",
                (order_id, item["product_id"], item["quantity"])
            )

            cursor.execute(
                "UPDATE products SET quantity_in_stock = quantity_in_stock - %s WHERE id=%s",
                (item["quantity"], item["product_id"])
            )

        conn.commit()

        session.pop("cart", None)

        return "✅ Order placed successfully!"

    except Exception as e:
        conn.rollback()
        return str(e)

    finally:
        cursor.close()
        conn.close()
@product_bp.route("/cart")
def view_cart():
    cart = session.get("cart", [])

    conn = get_db()
    cursor = conn.cursor()

    cart_items = []
    grand_total = 0

    for item in cart:
        cursor.execute(
            "SELECT p_name, price FROM products WHERE id=%s",
            (item["product_id"],)
        )
        product = cursor.fetchone()

        if product:
            name, price = product
            total = price * item["quantity"]
            grand_total += total

            cart_items.append({
                "product_id": item["product_id"],
                "name": name,
                "price": price,
                "quantity": item["quantity"],
                "total": total
            })

    cursor.close()
    conn.close()

    return render_template("cart.html", cart_items=cart_items, grand_total=grand_total)