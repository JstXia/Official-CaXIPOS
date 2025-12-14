from flask import Flask, request, jsonify
from db import get_conn
import hashlib

app = Flask(__name__)

@app.route("/login", methods=["POST"])
def login():
    try:
        d = request.get_json()
        print("Login data received:", d)  # Debug
        h = hashlib.sha256(d["password"].encode()).hexdigest()

        with get_conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT role FROM users WHERE username=%s AND password_hash=%s",
                (d["username"], h)
            )
            u = cur.fetchone()
            print("DB result:", u)  # Debug

        return jsonify(u if u else {"error": "Invalid"})

    except Exception as e:
        print("Login error:", e)  # Debug
        return jsonify({"error": str(e)}), 500


# ---------- PRODUCTS ----------
@app.route("/products", methods=["GET"])
def get_products():
    try:
        with get_conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT id, name, price, stock FROM products")
            rows = cur.fetchall()
        return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------- SELL ----------
@app.route("/sell", methods=["POST"])
def sell():
    data = request.get_json()
    if not data or "cashier" not in data or "items" not in data or "total" not in data:
        return jsonify({"error": "Missing sale data"}), 400

    try:
        with get_conn() as conn:
            cur = conn.cursor(dictionary=True)

            # insert sale
            cur.execute(
                "INSERT INTO sales (cashier, total) VALUES (%s, %s)",
                (data["cashier"], data["total"])
            )
            sale_id = cur.lastrowid

            # insert sale items + reduce stock
            for item in data["items"]:
                cur.execute(
                    "INSERT INTO sale_items (sale_id, product_id, qty, unit_price) "
                    "VALUES (%s, %s, %s, %s)",
                    (sale_id, item["pid"], item["qty"], item["price"])
                )

                cur.execute(
                    "UPDATE products SET stock = stock - %s "
                    "WHERE id = %s AND stock >= %s",
                    (item["qty"], item["pid"], item["qty"])
                )

            conn.commit()

        return jsonify({"success": True, "sale_id": sale_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
