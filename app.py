from flask import Flask, render_template, request, redirect, make_response, session, url_for
import sqlite3
from collections import Counter
import os

app = Flask(__name__)
app.secret_key = 'luxe_prime_vault_2026_immersion_core'

# Custom Filter for Indian Currency (₹1,24,999)
@app.template_filter('inr')
def inr_format(value):
    try:
        return "{:,}".format(int(value))
    except:
        return value

# --- DATABASE HEALING SYSTEM ---
DB_PATH = 'tech_store.db'

def fix_database():
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("SELECT email FROM users LIMIT 1")
            conn.close()
        except sqlite3.OperationalError:
            print("DB Corrupted. Resetting...")
            conn.close()
            os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''CREATE TABLE IF NOT EXISTS users 
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                     email TEXT UNIQUE, 
                     password TEXT)''')
    conn.commit()
    conn.close()
    print("Database is Healthy.")

# --- PRODUCT COLLECTION ---
PRODUCTS = {
    1: {"name": "Nebula Phone", "price": 124999, "img": "phone.jpg"},
    2: {"name": "Titan Laptop", "price": 185000, "img": "laptop.jpg"},
    3: {"name": "Zenith Watch", "price": 32500, "img": "watch.jpg"},
    4: {"name": "Sonic Buds", "price": 15999, "img": "earbuds.jpg"},
    5: {"name": "Pro Monitor", "price": 45000, "img": "monitor.jpg"},
    6: {"name": "Mechanical Keys", "price": 12500, "img": "keyboard.jpg"}
}

@app.route('/')
def index():
    lang = request.cookies.get('language', 'English')
    cart_data = request.cookies.get('cart', '')
    cart_list = cart_data.split(',') if cart_data else []
    return render_template('index.html', products=PRODUCTS, cart_list=cart_list, lang=lang, user=session.get('user'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        pwd = request.form.get('password')
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        user = conn.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
        if user:
            if user['password'] == pwd:
                session['user'] = email
                conn.close()
                return redirect(url_for('index'))
            conn.close()
            return "Neural mismatch: Wrong password."
        else:
            return "Identity not found. Please INITIALIZE_IDENTITY at the register portal."
    return render_template('login.html')

# ADDED REGISTER ROUTE
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        pwd = request.form.get('password')
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.execute('INSERT INTO users (email, password) VALUES (?, ?)', (email, pwd))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return "Identity already exists in the GRID."
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

@app.route('/update_cart/<int:id>/<action>')
def update_cart(id, action):
    current = request.cookies.get('cart', '').split(',')
    if action == 'add':
        current.append(str(id))
    elif action == 'remove' and str(id) in current:
        current.remove(str(id))
    new_cart_str = ','.join(filter(None, current))
    resp = make_response(redirect(request.referrer or url_for('index')))
    resp.set_cookie('cart', new_cart_str, max_age=60*60*24*7)
    return resp

@app.route('/cart')
def cart_page():
    lang = request.cookies.get('language', 'English')
    cart_data = request.cookies.get('cart', '')
    cart_ids = [int(i) for i in cart_data.split(',')] if cart_data else []
    counts = Counter(cart_ids)
    display_items = []
    subtotal = 0
    for p_id, qty in counts.items():
        if p_id in PRODUCTS:
            item = PRODUCTS[p_id].copy()
            item['id'] = p_id; item['qty'] = qty; item['total'] = item['price'] * qty
            subtotal += item['total']; display_items.append(item)
    gst = int(subtotal * 0.18)
    return render_template('cart.html', items=display_items, subtotal=subtotal, gst=gst, total=subtotal+gst, lang=lang, cart_count=len(cart_ids))

@app.route('/checkout')
def checkout():
    if not session.get('user'):
        return redirect(url_for('login'))
    qr_url = "https://i.guim.co.uk"
    return render_template('payment.html', email=session.get('user'), qr=qr_url)

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/set_lang/<lang>')
def set_lang(lang):
    resp = make_response(redirect(request.referrer or url_for('index')))
    resp.set_cookie('language', lang, max_age=60*60*24*30)
    return resp

if __name__ == '__main__':
    fix_database()
    app.run(debug=True)
