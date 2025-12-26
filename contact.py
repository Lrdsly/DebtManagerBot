# I Love You <3
import sqlite3

conn = sqlite3.connect("db.sqlite3")
conn.execute("PRAGMA foreign_keys = ON;")

cu = conn.cursor()

cu.execute(""" CREATE TABLE IF NOT EXISTS contacts (
           id INTEGER PRIMARY KEY AUTOINCREMENT,
           owner_id INTEGER NOT NULL,    
           contact_id INTEGER NOT NULL,
           FOREIGN KEY (owner_id) REFERENCES users(id),
           FOREIGN KEY (contact_id) REFERENCES users(id))
           """)

class Contact():

    def create(self, owner_id, contact_id):
        cu.execute("SELECT * From contacts WHERE (owner_id, contact_id) = (?, ?)", (owner_id, contact_id))
        contact = cu.fetchone()
        if contact == None:
            cu.execute("INSERT INTO contacts (owner_id, contact_id) VALUES (?, ?)", (owner_id, contact_id))
            conn.commit()

            cu.execute("SELECT * FROM contacts WHERE (owner_id, contact_id) = (?, ?)", (owner_id, cu.lastrowid))
            contact = cu.fetchone()
            return contact
        return contact

    def find_contacts(self, owner_id):
        cu.execute("SELECT * FROM contacts WHERE owner_id = ?", (owner_id,))
        contacts = cu.fetchall()
        return contacts
    