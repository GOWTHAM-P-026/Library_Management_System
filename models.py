import sqlite3
from datetime import datetime
import hashlib
import os

class Database:
    def __init__(self, db_name='library.db'):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'member',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create books table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS book (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT UNIQUE NOT NULL,
                genre TEXT,
                description TEXT,
                total_copies INTEGER DEFAULT 1,
                available_copies INTEGER DEFAULT 1,
                published_year INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create members table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS member (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                address TEXT,
                membership_date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS "transaction" (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                member_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                issue_date TEXT DEFAULT CURRENT_TIMESTAMP,
                due_date TEXT NOT NULL,
                return_date TEXT,
                fine REAL DEFAULT 0.0,
                status TEXT DEFAULT 'issued',
                FOREIGN KEY (book_id) REFERENCES book (id),
                FOREIGN KEY (member_id) REFERENCES member (id),
                FOREIGN KEY (user_id) REFERENCES user (id)
            )
        ''')

        # Ensure a default admin user exists (for librarian access)
        cursor.execute("SELECT COUNT(*) FROM user WHERE username = 'admin'")
        admin_exists = cursor.fetchone()[0] > 0
        if not admin_exists:
            default_username = 'admin'
            default_email = 'admin@example.com'
            default_password = hashlib.sha256('admin123'.encode()).hexdigest()
            cursor.execute(
                'INSERT OR IGNORE INTO user (username, email, password, role) VALUES (?, ?, ?, ?)',
                (default_username, default_email, default_password, 'librarian')
            )
        
        conn.commit()
        conn.close()

# Initialize database
db = Database()

class User:
    @staticmethod
    def create(username, email, password, role='member'):
        conn = db.get_connection()
        cursor = conn.cursor()
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute('INSERT INTO user (username, email, password, role) VALUES (?, ?, ?, ?)',
                      (username, email, hashed_password, role))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    
    @staticmethod
    def get_by_username(username):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'password': user[3],
                'role': user[4],
                'created_at': user[5]
            }
        return None
    
    @staticmethod
    def get_by_id(user_id):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'password': user[3],
                'role': user[4],
                'created_at': user[5]
            }
        return None

class Book:
    @staticmethod
    def create(title, author, isbn, genre=None, description=None, total_copies=1, published_year=None):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO book (title, author, isbn, genre, description, total_copies, available_copies, published_year) 
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      (title, author, isbn, genre, description, total_copies, total_copies, published_year))
        book_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return book_id
    
    @staticmethod
    def get_all():
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM book')
        books = cursor.fetchall()
        conn.close()
        return [{
            'id': book[0],
            'title': book[1],
            'author': book[2],
            'isbn': book[3],
            'genre': book[4],
            'description': book[5],
            'total_copies': book[6],
            'available_copies': book[7],
            'published_year': book[8],
            'created_at': book[9]
        } for book in books]
    
    @staticmethod
    def get_by_id(book_id):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM book WHERE id = ?', (book_id,))
        book = cursor.fetchone()
        conn.close()
        if book:
            return {
                'id': book[0],
                'title': book[1],
                'author': book[2],
                'isbn': book[3],
                'genre': book[4],
                'description': book[5],
                'total_copies': book[6],
                'available_copies': book[7],
                'published_year': book[8],
                'created_at': book[9]
            }
        return None
    
    @staticmethod
    def update(book_id, **kwargs):
        conn = db.get_connection()
        cursor = conn.cursor()
        set_clause = ', '.join([f'{key} = ?' for key in kwargs.keys()])
        values = list(kwargs.values()) + [book_id]
        cursor.execute(f'UPDATE book SET {set_clause} WHERE id = ?', values)
        conn.commit()
        conn.close()
    
    @staticmethod
    def delete(book_id):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM book WHERE id = ?', (book_id,))
        conn.commit()
        conn.close()

class Member:
    @staticmethod
    def create(name, email, phone=None, address=None):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO member (name, email, phone, address) VALUES (?, ?, ?, ?)',
                      (name, email, phone, address))
        member_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return member_id
    
    @staticmethod
    def get_all():
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM member')
        members = cursor.fetchall()
        conn.close()
        return [{
            'id': member[0],
            'name': member[1],
            'email': member[2],
            'phone': member[3],
            'address': member[4],
            'membership_date': datetime.strptime(member[5], '%Y-%m-%d %H:%M:%S') if member[5] else None
        } for member in members]

class Transaction:
    @staticmethod
    def create(book_id, member_id, user_id, due_date):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO "transaction" (book_id, member_id, user_id, due_date) 
                         VALUES (?, ?, ?, ?)''',
                      (book_id, member_id, user_id, due_date))
        transaction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return transaction_id
    
    @staticmethod
    def get_all():
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM "transaction"')
        transactions = cursor.fetchall()
        conn.close()
        return [{
            'id': transaction[0],
            'book_id': transaction[1],
            'member_id': transaction[2],
            'user_id': transaction[3],
            'issue_date': datetime.strptime(transaction[4], '%Y-%m-%d %H:%M:%S') if transaction[4] else None,
            'due_date': datetime.strptime(transaction[5], '%Y-%m-%d') if transaction[5] else None,
            'return_date': datetime.strptime(transaction[6], '%Y-%m-%d') if transaction[6] else None,
            'fine': transaction[7],
            'status': transaction[8]
        } for transaction in transactions]
    
    @staticmethod
    def update(transaction_id, **kwargs):
        conn = db.get_connection()
        cursor = conn.cursor()
        set_clause = ', '.join([f'{key} = ?' for key in kwargs.keys()])
        values = list(kwargs.values()) + [transaction_id]
        cursor.execute(f'UPDATE "transaction" SET {set_clause} WHERE id = ?', values)
        conn.commit()
        conn.close()