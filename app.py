from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey123'

DB = 'users.db'

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route('/', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            error = 'Заполни все поля!'
        else:
            with get_db() as conn:
                user = conn.execute(
                    'SELECT * FROM users WHERE username = ? AND password = ?',
                    (username, hash_password(password))
                ).fetchone()
            if user:
                session['user'] = username
                return redirect(url_for('dashboard'))
            else:
                error = 'Неверный ник или пароль!'
    
    return render_template('login.html', error=error)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    
    error = None
    success = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm', '').strip()
        
        if not username or not password or not confirm:
            error = 'Заполни все поля!'
        elif len(username) < 3:
            error = 'Ник должен быть минимум 3 символа!'
        elif len(password) < 6:
            error = 'Пароль должен быть минимум 6 символов!'
        elif password != confirm:
            error = 'Пароли не совпадают!'
        else:
            try:
                with get_db() as conn:
                    conn.execute(
                        'INSERT INTO users (username, password) VALUES (?, ?)',
                        (username, hash_password(password))
                    )
                success = 'Аккаунт создан! Теперь войди.'
            except sqlite3.IntegrityError:
                error = 'Такой ник уже занят!'
    
    return render_template('register.html', error=error, success=success)

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['user'])

@app.route('/game/gd')
def game_gd():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('game_gd.html', username=session['user'])

@app.route('/game/parkour')
def game_parkour():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('game_parkour.html', username=session['user'])

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
