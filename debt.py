import sqlite3

from user import *

# Enter your code here.

conn = sqlite3.connect("db.sqlite3")
cu = conn.cursor()

cu.execute("""CREATE TABLE IF NOT EXISTS debt(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                debter_username INTEGER NOT NULL,
                creditor_username INTEGER NOT NULL,
                status TEXT NOT NULL CHECK(status in ('pending', 'confirmed', 'rejected', 'payed'))
            )""")

class Debt():
    
    def find_debt_id(self, debter_username):
        # Find Debt From Creditor ID
        cu.execute("SELECT * FROM debt WHERE debter_username = ?", (debter_username,))
        debts = cu.fetchall()
        return debts
    
    def find_credit_id(self, crediter_id):
        # Find Debt From Creditor ID
        cu.execute("SELECT * FROM debt WHERE creditor_username = ?", (crediter_id,))
        credits = cu.fetchall()
        return credits
    
    def find_debt(self, id) -> list:
        # Find Debt From Debt ID
        cu.execute("SELECT * FROM debt WHERE id = ?", (id,))
        debt = cu.fetchone()
        if debt == None :
            return 0
        return debt

    def add_debt(self, amount, debter_username: str, creditor_username: str):
        cu.execute("INSERT INTO debt (amount, debter_username, creditor_username, status) VALUES (?, ?, ?, ?)", (amount, debter_username, creditor_username, "pending"))
        conn.commit()
        return self.find_debt(cu.lastrowid)
        
    def change_status(self, id: int, status: str):
        STATUS = ('confirmed', 'rejected', 'payed')
        if Debt().find_debt(id) != 0:
            if status.lower() in STATUS:    
                cu.execute("UPDATE debt SET status = ? WHERE id = ?", (status.lower(), id))
                conn.commit()
                return "Done"
            return "Status is not valied"
        return "Debt ID Not Found"

    def calculate_result(self, username1: str, username2: str) -> int:
        # username2 should pay to username1
        cu.execute("SELECT * FROM debt WHERE (debter_username, creditor_username) = (?, ?)", (username1, username2))
        debter_1 = cu.fetchall()
        print(debter_1)
        cu.execute("SELECT * FROM debt WHERE (debter_username, creditor_username) = (?, ?)", (username2, username1))
        debter_2 = cu.fetchall()
        print(debter_2)
        
        total_debt = 0
        for row in debter_1:
            print(row)
            if row[4] == "confirmed":
                total_debt -+ row[1]
                print(total_debt)
        for row in debter_2:
            print(row)
            if row[4] == "confirmed":
                total_debt += row[1]
                print(total_debt)
        
        return total_debt
