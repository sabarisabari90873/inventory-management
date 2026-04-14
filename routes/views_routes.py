from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

view_bp = Blueprint("view", __name__)

@view_bp.route("/orders")
def view_orders():
    conn = get_db()
    cursor = conn.cursor()

    query = """
    SELECT 
        o.id,
        u.username,
        p.p_name,
        oi.quantity,
        p.price,
        (oi.quantity * p.price) AS total,
        o.date
    FROM orders o
    JOIN users u ON o.user_id = u.id
    JOIN ordered_items oi ON o.id = oi.order_id
    JOIN products p ON oi.product_id = p.id
    ORDER BY o.id DESC
    """

    cursor.execute(query)
    orders = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("view_orders.html", orders=orders)