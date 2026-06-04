import sqlite3

def display_expenses():
    DB_PATH = "expenses.db"
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM expenses ORDER BY date DESC')
    rows = cursor.fetchall()
    
    print('\n' + '='*110)
    print('EXPENSE TRACKER DATABASE - expenses.db'.center(110))
    print('='*110)
    print(f"{'ID':<5} {'Date':<12} {'Category':<15} {'Subcategory':<15} {'Amount':<12} {'Note':<45}")
    print('-'*110)
    
    total = 0
    for row in rows:
        expense_id, date, amount, category, subcategory, note = row
        subcategory_str = str(subcategory) if subcategory else "-"
        note_str = str(note) if note else "-"
        print(f"{expense_id:<5} {date:<12} {category:<15} {subcategory_str:<15} ${amount:<11.2f} {note_str:<45}")
        total += amount
    
    print('-'*110)
    print(f"{'TOTAL EXPENSES:':<50} ${total:.2f}")
    print('='*110 + '\n')
    
    conn.close()

if __name__ == "__main__":
    display_expenses()
