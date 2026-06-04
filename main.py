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
        cursor.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY id ASC
            """,
            (start_date, end_date)
            )
        cols= [desc[0] for desc in cursor.description]
        return [dict(zip(cols, row)) for row in cursor.fetchall()]

@mcp.tool()
def summarise_expenses(category: str = None, start_date: str = None, end_date: str = None) -> dict:
    """Summarize expenses with total amount, count, and average by category."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Query for overall summary
        cursor.execute(
            """
            SELECT 
                COUNT(*) as total_count,
                SUM(amount) as total_amount,
                AVG(amount) as average_amount,
                MIN(amount) as min_amount,
                MAX(amount) as max_amount
            FROM expenses
            WHERE date BETWEEN ? AND ?
            """,
            (start_date, end_date)
        )
        overall = cursor.fetchone()
        
        # Query for summary by category
        cursor.execute(
            """
            SELECT 
                category,
                COUNT(*) as count,
                SUM(amount) as total,
                AVG(amount) as average
            FROM expenses
            WHERE date BETWEEN ? AND ?
            GROUP BY category
            ORDER BY total DESC
            """,
            (start_date, end_date)
        )
        
        category_data = cursor.fetchall()
        category_summary = [
            {
                "category": row[0],
                "count": row[1],
                "total": row[2],
                "average": row[3]
            }
            for row in category_data
        ]
        
        return {
            "overall": {
                "total_count": overall[0],
                "total_amount": overall[1],
                "average_amount": overall[2],
                "min_amount": overall[3],
                "max_amount": overall[4]
            },
            "by_category": category_summary
        }

    
if __name__ == "__main__":
    mcp.run()