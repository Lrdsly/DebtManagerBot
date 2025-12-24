import sqlite3

from contact import *
# Enter your code here.


# Connect to database
conn = sqlite3.connect("db.sqlite3")
cu = conn.cursor()
cu.execute(""" CREATE TABLE IF NOT EXISTS users(
           id INTEGER PRIMARY KEY AUTOINCREMENT,
           username TEXT NOT NULL,
           joined DATETIME DEFAULT CURRENT_TIMESTAMP
           )""")

contact = Contact()

class User():

    def create(self, username) -> list:
        # user = [id, username, date_joined]
        # there is no @ in username
        cu.execute("SELECT * From users WHERE username = ?", (username.lower(),))
        user = cu.fetchone()
        if user == None:
            cu.execute("INSERT INTO users (username) VALUES (?)", (username.lower(),))
            conn.commit()

            cu.execute("SELECT * FROM users WHERE id = ?", (cu.lastrowid,))
            user = cu.fetchone()
            return user
        return user

    def get_username(self, username: str) -> list:
        # user = [id, username, data_joined] 
        # there is no @ in username
        cu.execute("SELECT * FROM users WHERE username = ?", (username.lower(),))
        user = cu.fetchone()
        if user == None:
            return 0
        return user
    
    def get_id(self, id) -> list:
        # user = [id, username, date_joined]
        # there is no @ in username
        cu.execute("SELECT * FROM users WHERE id = ?", (id,))
        user = cu.fetchone()
        if user == None:
            return 0
        return user
    
    def get_contacts(self, owner_id: int) -> list:
        contacts = contact.find_contacts(owner_id)
        return contacts

    def create_contact(self, owner_id: int, contact_id: int):
        _contact = contact.create(owner_id, contact_id)
        return _contact