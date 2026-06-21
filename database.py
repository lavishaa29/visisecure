import sqlite3

def connect_db():
    return sqlite3.connect('atm_database.db')

def create_users_table():
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Users(
        
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        pin TEXT NOT NULL,
        balance REAL DEFAULT 0.0);
    ''')
    conn.commit()
    conn.close()
    
def create_transactions_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Transactions (
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        transaction_type TEXT NOT NULL,
        amount REAL NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES Users(user_id)
    );
    ''')
    conn.commit()
    conn.close()

def add_user(name,pin,balance=0.0):
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute('''
    INSERT INTO Users (name, pin, balance) VALUES (?, ?, ?)
    ''', (name, pin, balance))
    conn.commit()
    conn.close()

def authenticate_user(user_id, pin):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT * FROM Users WHERE user_id = ? AND pin = ?
    ''', (user_id, pin))
    user = cursor.fetchone()
    conn.close()
    return user

def withdraw(user_id, amount):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT balance FROM Users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    if user and user[3] >= amount:
        cursor.execute('UPDATE Users SET balance = balance - ? WHERE user_id = ?', (amount, user_id))
        cursor.execute('''
        INSERT INTO Transactions (user_id, transaction_type, amount) VALUES (?, 'withdrawal', ?)
        ''', (user_id, amount))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False

def deposit(user_id, amount):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE Users SET balance = balance + ? WHERE user_id = ?', (amount, user_id))
    cursor.execute('''
    INSERT INTO Transactions (user_id, transaction_type, amount) VALUES (?, 'deposit', ?)
    ''', (user_id, amount))
    conn.commit()
    conn.close()
def view_transactions(user_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Transactions WHERE user_id = ? ORDER BY timestamp DESC', (user_id,))
    transactions = cursor.fetchall()
    conn.close()
    return transactions

