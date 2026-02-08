from flask import Blueprint, request, jsonify
import mysql.connector
import hashlib

login_bp = Blueprint('login_bp', __name__)

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="galaxy_auth"
)
cursor = conn.cursor(dictionary=True)

def hash_password(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

def is_display_name_unique(name):
    cursor.execute("SELECT * FROM users WHERE display_name = %s", (name,))
    return cursor.fetchone() is None

@login_bp.route('/signup', methods=['POST'])
def signup():
    data = request.json
    name = data['name']
    dob = data['dob']
    email = data['email']
    password = hash_password(data['password'])
    phone = data['phone']
    display_name = data['display_name']
    
    if not is_display_name_unique(display_name):
        return jsonify({'success': False, 'message': 'Display name already taken'})

    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        return jsonify({'success': False, 'message': 'Email already exists'})
    
    cursor.execute("""
        INSERT INTO users (name, dob, email, password, phone, display_name, provider)
        VALUES (%s, %s, %s, %s, %s, %s, 'manual')
    """, (name, dob, email, password, phone, display_name))
    conn.commit()
    return jsonify({'success': True})

@login_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data['email']
    password = hash_password(data['password'])

    cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
    user = cursor.fetchone()
    if user:
        return jsonify({'success': True, 'name': user['name'], 'display_name': user['display_name']})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'})
@login_bp.route('/check-display-name')
def check_display_name():
    name = request.args.get('name')
    cursor.execute("SELECT * FROM users WHERE display_name = %s", (name,))
    return jsonify({'available': cursor.fetchone() is None})
