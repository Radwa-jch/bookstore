from flask import Flask, request, jsonify
import os
from werkzeug.utils import secure_filename
import time
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


# ----------- DATABASE CONNECTION ----------
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


# ----------- ROUTES ----------------------

from flask import send_from_directory

@app.route('/uploads/<path:filename>')
def serve_uploads(filename):
    return send_from_directory('uploads', filename)

# Home test route
@app.route("/")
def home():
    return "Online Bookshop Backend Running!"


# Get all books
@app.route("/books", methods=["GET"])
def get_books():
    conn = get_db_connection()
    category = request.args.get('category')
    limit = request.args.get('limit')
    offset = request.args.get('offset')

    query = "SELECT * FROM books"
    params = []
    if category:
        query += " WHERE category = ?"
        params.append(category)

    if limit:
        query += " LIMIT ?"
        params.append(int(limit))
        if offset:
            query += " OFFSET ?"
            params.append(int(offset))

    books = conn.execute(query, params).fetchall()
    conn.close()

    return jsonify([dict(b) for b in books])


# Get one book by ID
@app.route("/books/<int:id>", methods=["GET"])
def get_book(id):
    conn = get_db_connection()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (id,)).fetchone()
    conn.close()

    if book is None:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(dict(book))


# Add a new book
# @app.route("/books", methods=["POST"])
# def add_book():
#     data = request.get_json()

#     title = data.get("title")
#     author = data.get("author")
#     price = data.get("price")
#     description = data.get("description", "")
#     image_url = data.get("image_url", "")
#     category = data.get("category", "")
#     rating = data.get("rating")

#     conn = get_db_connection()
#     conn.execute(
#         "INSERT INTO books (title, author, price, description, image_url, category, rating) VALUES (?, ?, ?, ?, ?, ?, ?)",
#         (title, author, price, description, image_url, category, rating),
#     )
#     conn.commit()
#     conn.close()

#     return jsonify({"message": "Book added successfully"})


#ADD NEW BOOK FROM ADMIN PANEL
@app.route("/books", methods=["POST"])
def add_book():
    title = request.form.get("title")
    author = request.form.get("author")
    price = request.form.get("price")
    description = request.form.get("description", "")
    category = request.form.get("category")
    rating = request.form.get("rating")

    # ----- IMAGE HANDLING -----
    image_file = request.files.get("image")
    image_url = request.form.get("image_url")

    final_image = ""

    # IMAGE FROM FILE INPUT -- save to uploads with safe, unique name
    if image_file and image_file.filename:
        filename = secure_filename(image_file.filename)
        # prefix with timestamp to avoid collisions
        unique_name = f"{int(time.time())}_{filename}"
        uploads_dir = os.path.join(os.getcwd(), 'uploads')
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir, exist_ok=True)
        image_file.save(os.path.join(uploads_dir, unique_name))
        final_image = unique_name
    # IMAGE PROVIDED AS REMOTE URL
    elif image_url:
        final_image = image_url

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO books (title, author, price, description, image_url, category, rating) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, author, price, description, final_image, category, rating),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()

    return jsonify({"message": "Book added successfully", "id": new_id}), 201



# Update a book
@app.route("/books/<int:id>", methods=["PUT"])
def update_book(id):
    data = request.get_json()

    conn = get_db_connection()
    conn.execute(
        "UPDATE books SET title=?, author=?, price=?, description=?, image_url=?, category=?, rating=? WHERE id=?",
        (data["title"], data["author"], data["price"], data.get("description", ""), data.get("image_url", ""), data.get("category", ""), data.get("rating"), id),
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Book updated successfully"})


# Delete a book
@app.route("/books/<int:id>", methods=["DELETE"])
def delete_book(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM books WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Book deleted successfully"})


# Search books
@app.route("/search", methods=["GET"])
def search_books():
    query = request.args.get("q", "")
    limit = request.args.get("limit")
    offset = request.args.get("offset")

    conn = get_db_connection()
    sql = "SELECT * FROM books WHERE title LIKE ? OR author LIKE ?"
    params = [f"%{query}%", f"%{query}%"]
    if limit:
        sql += " LIMIT ?"
        params.append(int(limit))
        if offset:
            sql += " OFFSET ?"
            params.append(int(offset))

    books = conn.execute(sql, params).fetchall()
    conn.close()

    return jsonify([dict(b) for b in books])


# ----------- CART (SIMPLE) --------------
# This is NOT stored in DB. Just demonstration.


def _get_token_from_header():
    auth = request.headers.get('Authorization')
    if not auth:
        return None
    parts = auth.split()
    if len(parts) == 2 and parts[0].lower() == 'token':
        return parts[1]
    return None


@app.route('/cart', methods=['GET'])
def get_cart():
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE token = ?', (token,)).fetchone()
    if not user:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 401

    items = conn.execute('''
        SELECT ci.id as cart_item_id, ci.book_id, ci.quantity, b.title, b.author, b.price, b.image_url
        FROM cart_items ci JOIN books b ON ci.book_id = b.id
        WHERE ci.user_id = ?
    ''', (user['id'],)).fetchall()
    conn.close()

    return jsonify([dict(i) for i in items])


@app.route('/cart', methods=['POST'])
def add_to_cart():
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json() or {}
    book_id = data.get('book_id')
    quantity = int(data.get('quantity', 1))

    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE token = ?', (token,)).fetchone()
    if not user:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 401

    # upsert cart item
    existing = conn.execute('SELECT id, quantity FROM cart_items WHERE user_id = ? AND book_id = ?', (user['id'], book_id)).fetchone()
    if existing:
        conn.execute('UPDATE cart_items SET quantity = ? WHERE id = ?', (existing['quantity'] + quantity, existing['id']))
    else:
        conn.execute('INSERT INTO cart_items (user_id, book_id, quantity) VALUES (?, ?, ?)', (user['id'], book_id, quantity))

    conn.commit()
    conn.close()

    return jsonify({'message': 'Added to cart'})


@app.route('/cart/<int:item_id>', methods=['PUT'])
def update_cart_item(item_id):
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json() or {}
    quantity = int(data.get('quantity', 1))

    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE token = ?', (token,)).fetchone()
    if not user:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 401

    res = conn.execute('UPDATE cart_items SET quantity = ? WHERE id = ? AND user_id = ?', (quantity, item_id, user['id']))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Cart item updated'})


@app.route('/cart/<int:item_id>', methods=['DELETE'])
def delete_cart_item(item_id):
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE token = ?', (token,)).fetchone()
    if not user:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 401

    conn.execute('DELETE FROM cart_items WHERE id = ? AND user_id = ?', (item_id, user['id']))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Removed from cart'})


@app.route('/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    cats = conn.execute('SELECT DISTINCT category FROM books').fetchall()
    conn.close()
    return jsonify([c['category'] for c in cats if c['category']])


@app.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')
    birthday = data.get('birthday')
    role = data.get('role', 'customer')

    if not email or not password:
        return jsonify({'error': 'email and password required'}), 400

    hashed = generate_password_hash(password)
    token = str(uuid.uuid4())

    conn = get_db_connection()
    try:
        # Correct number of placeholders for all columns
        conn.execute('INSERT INTO users (email, password, birthday, token , role) VALUES (?, ?, ?, ?, ?)', (email, hashed, birthday, token , role))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Email already registered'}), 400

    user = conn.execute('SELECT id, email, birthday , role FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()

    return jsonify({'token': token, 'user': dict(user)}), 201


@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'email and password required'}), 400

    conn = get_db_connection()
    user = conn.execute('SELECT id, email, password, birthday , role FROM users WHERE email = ?', (email,)).fetchone()
    if not user:
        conn.close()
        return jsonify({'error': 'Invalid credentials'}), 401

    if not check_password_hash(user['password'], password):
        conn.close()
        return jsonify({'error': 'Invalid credentials'}), 401

    token = str(uuid.uuid4())
    conn.execute('UPDATE users SET token = ? WHERE id = ?', (token, user['id']))
    conn.commit()
    conn.close()

    return jsonify({'token': token, 'user': {'id': user['id'], 'email': user['email'], 'birthday': user['birthday'] , 'role': user['role']}})



@app.route('/auth/logout', methods=['POST'])
def logout():
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE token = ?', (token,)).fetchone()
    if not user:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 401

    conn.execute('UPDATE users SET token = NULL WHERE id = ?', (user['id'],))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Logged out'})


    # NEW CODING

@app.route('/auth/me', methods=['GET'])
def get_current_user():
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    user = conn.execute(
        'SELECT id, email, birthday, role FROM users WHERE token = ?',
        (token,)
    ).fetchone()
    conn.close()

    if not user:
        return jsonify({'error': 'Invalid or expired token'}), 401

    return jsonify({'user': dict(user)})

    # END NEW CODING

@app.route('/orders', methods=['POST'])
def create_order():
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json() or {}
    address = data.get('address')
    phone = data.get('phone')

    if not address or not phone:
        return jsonify({'error': 'Address and phone required'}), 400

    conn = get_db_connection()
    user = conn.execute(
        'SELECT id FROM users WHERE token = ?',
        (token,)
    ).fetchone()

    if not user:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 401

    cart_items = conn.execute('''
        SELECT ci.book_id, ci.quantity, b.price
        FROM cart_items ci
        JOIN books b ON ci.book_id = b.id
        WHERE ci.user_id = ?
    ''', (user['id'],)).fetchall()

    if not cart_items:
        conn.close()
        return jsonify({'error': 'Cart is empty'}), 400

    cur = conn.cursor()
    cur.execute(
        'INSERT INTO orders (user_id, address, phone, status, created_at) VALUES (?, ?, ?, ?, datetime("now"))',
        (user['id'], address, phone, 'pending')
    )
    order_id = cur.lastrowid

    for item in cart_items:
        cur.execute(
            'INSERT INTO order_items (order_id, book_id, quantity, price) VALUES (?, ?, ?, ?)',
            (order_id, item['book_id'], item['quantity'], item['price'])
        )

    # clear cart
    conn.execute('DELETE FROM cart_items WHERE user_id = ?', (user['id'],))

    conn.commit()
    conn.close()

    return jsonify({'message': 'Order created', 'order_id': order_id}), 201

@app.route('/cart/clear', methods=['POST'])
def clear_cart():
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    user = conn.execute(
        'SELECT id FROM users WHERE token = ?',
        (token,)
    ).fetchone()

    if not user:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 401

    conn.execute('DELETE FROM cart_items WHERE user_id = ?', (user['id'],))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Cart cleared'})

    #To show orders to admin
@app.route('/admin/orders', methods=['GET'])
def get_all_orders():
    token = _get_token_from_header()
    if not token:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    admin = conn.execute(
        'SELECT id, role FROM users WHERE token = ?',
        (token,)
    ).fetchone()

    if not admin or admin['role'] != 'admin':
        conn.close()
        return jsonify({'error': 'Forbidden'}), 403

    orders = conn.execute('''
        SELECT o.id, u.email, o.address, o.phone, o.status, o.created_at
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
    ''').fetchall()

    result = []
    for o in orders:
        items = conn.execute('''
            SELECT b.title, oi.quantity, oi.price
            FROM order_items oi
            JOIN books b ON oi.book_id = b.id
            WHERE oi.order_id = ?
        ''', (o['id'],)).fetchall()

        result.append({
            'id': o['id'],
            'email': o['email'],
            'address': o['address'],
            'phone': o['phone'],
            'status': o['status'],
            'created_at': o['created_at'],
            'items': [dict(i) for i in items]
        })

    conn.close()
    return jsonify(result)

@app.route('/admin/orders/<int:order_id>', methods=['PUT'])
def update_order_status(order_id):
    token = _get_token_from_header()
    data = request.get_json() or {}
    new_status = data.get('status')

    if new_status not in ['pending', 'accepted', 'rejected', 'shipped']:
        return jsonify({'error': 'Invalid status'}), 400

    conn = get_db_connection()
    admin = conn.execute(
        'SELECT role FROM users WHERE token = ?',
        (token,)
    ).fetchone()

    if not admin or admin['role'] != 'admin':
        conn.close()
        return jsonify({'error': 'Forbidden'}), 403

    conn.execute(
        'UPDATE orders SET status = ? WHERE id = ?',
        (new_status, order_id)
    )
    conn.commit()
    conn.close()

    return jsonify({'message': 'Order updated'})


# ----------- RUN APP --------------------
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    # users table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        birthday TEXT,
        token TEXT,
        role TEXT DEFAULT 'customer'
    )
    ''')

    # books table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT,
        price REAL,
        description TEXT,
        image_url TEXT,
        category TEXT,
        rating INTEGER
    )
    ''')

    # cart items table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS cart_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        book_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL DEFAULT 1,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(book_id) REFERENCES books(id)
    )
    ''')
    # orders table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        address TEXT NOT NULL,
        phone TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        created_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    ''')

# order items table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS order_items (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       order_id INTEGER NOT NULL,
       book_id INTEGER NOT NULL,
       quantity INTEGER NOT NULL,
       price REAL,
       FOREIGN KEY(order_id) REFERENCES orders(id),
       FOREIGN KEY(book_id) REFERENCES books(id)
    )
    ''')

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    app.run(debug=True)


