import sqlite3
from pathlib import Path
from fastmcp import FastMCP
from datetime import datetime
from typing import List, Tuple

# Database setup
DB_PATH = Path(__file__).parent / "expenses.db"

mcp = FastMCP(name="ExpenseTracker")

def init_db():
    """Initialize the SQLite database and create tables if they don't exist."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT,
                subcategory TEXT,
                note TEXT
            )
        ''')
    
init_db()

@mcp.tool()
def add_expense(date: str, amount: float, category: str = "General", subcategory: str = None, note: str = None):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO expenses (date, amount, category, subcategory, note)
            VALUES (?, ?, ?, ?, ?)
        ''', (date, amount, category, subcategory, note))
        return {"status": "success", "id": cursor.lastrowid}

@mcp.tool()
def list_expenses(category: str = None, start_date: str = None, end_date: str = None) -> List[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, date, amount, category, subcategory, note FROM expenses ORDER BY id ASC")
        cols= [desc[0] for desc in cursor.description]
        return [dict(zip(cols, row)) for row in cursor.fetchall()]
    
if __name__ == "__main__":
    mcp.run()