import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List
import random

class ReturnDatabase:
    def __init__(self, db_path: str = "returns.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                product_name TEXT,
                category TEXT,
                price REAL,
                shipping_cost REAL DEFAULT 0,
                order_date TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS returns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                return_date TEXT,
                reason TEXT,
                condition TEXT,
                status TEXT,
                refund_amount REAL DEFAULT 0,
                FOREIGN KEY (order_id) REFERENCES orders(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_order(self, order: Dict) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO orders (customer_id, product_name, category, price, shipping_cost, order_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            order['customer_id'],
            order['product_name'],
            order.get('category', 'Home'),
            order['price'],
            order.get('shipping_cost', 0),
            order.get('order_date', datetime.now().isoformat())
        ))
        
        order_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return order_id
    
    def add_return(self, return_data: Dict) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO returns (order_id, return_date, reason, condition, status, refund_amount)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            return_data['order_id'],
            return_data.get('return_date', datetime.now().isoformat()),
            return_data['reason'],
            return_data['condition'],
            return_data['status'],
            return_data.get('refund_amount', 0)
        ))
        
        return_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return return_id
    
    def get_all_orders(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM orders ORDER BY order_date DESC')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_all_returns(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.*, o.product_name, o.price, o.customer_id
            FROM returns r
            JOIN orders o ON r.order_id = o.id
            ORDER BY r.return_date DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def generate_sample_data(self):
        # Sample orders
        orders = [
            {'customer_id': 1, 'product_name': 'Laptop', 'category': 'Electronics', 'price': 899.99, 'shipping_cost': 0, 
             'order_date': (datetime.now() - timedelta(days=10)).isoformat()},
            {'customer_id': 2, 'product_name': 'T-Shirt', 'category': 'Clothing', 'price': 29.99, 'shipping_cost': 5.99,
             'order_date': (datetime.now() - timedelta(days=20)).isoformat()},
            {'customer_id': 1, 'product_name': 'Coffee Maker', 'category': 'Home', 'price': 79.99, 'shipping_cost': 0,
             'order_date': (datetime.now() - timedelta(days=5)).isoformat()},
            {'customer_id': 3, 'product_name': 'Headphones', 'category': 'Electronics', 'price': 149.99, 'shipping_cost': 0,
             'order_date': (datetime.now() - timedelta(days=40)).isoformat()},
        ]
        
        for order in orders:
            self.add_order(order)

return_db = ReturnDatabase()
