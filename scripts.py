import sqlite3
from datetime import datetime


def create_table():
    conn = sqlite3.connect("mydb.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE,
        first_name TEXT,
        subscribed_at TEXT
        );
    """ )
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pets
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        pet_type TEXT,
        birthday TEXT,
        user_id INTEGER,
        FOREIGN KEY (user_id) REFERENCES users (id)
                              
        );
   """ )
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
        description TEXT,
        date TEXT,
        user_id INTEGER,          
        pet_id INTEGER, 
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (pet_id) REFERENCES pets (id)          
         );
    """)

def create_user(user_name, user_id):
    conn = sqlite3.connect("mydb.db")
    cursor = conn.cursor()
    try:
        cursor.execute(""" INSERT INTO users(user_id, first_name, subscribed_at)
                   VALUES(?,?,?) """,
                   (user_id, user_name, datetime.now()) )
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()

def create_pet(pet_name, pet_type, pet_date, user_id):
    conn = sqlite3.connect("mydb.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT id FROM users WHERE user_id = ?""",(user_id,))
    user = cursor.fetchone()        
    cursor.execute("INSERT INTO pets(name, pet_type, birthday, user_id) VALUES(?,?,?,?)",
                   (pet_name, pet_type, pet_date, user[0]))
    conn.commit()


def get_all_pets_for_user(user_id):
    conn = sqlite3.connect("mydb.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT id FROM users WHERE user_id = ?""",(user_id,))
    user = cursor.fetchone()    
    cursor.execute("SELECT id, name, pet_type FROM pets WHERE user_id=?", (user[0],))
    return cursor.fetchall()

def create_event(event_description, date, pet_id, user_id):
    conn = sqlite3.connect("mydb.db")
    cursor = conn.cursor()
    pet_id = int(pet_id.split(":")[0])
    cursor.execute("""SELECT id FROM users WHERE user_id = ?""",(user_id,))
    user = cursor.fetchone()
    cursor.execute("INSERT INTO events(description, date, user_id, pet_id) VALUES(?,?,?,?)",
                   (event_description, date, user[0], pet_id ))
    conn.commit()


def get_users():
    conn = sqlite3.connect("mydb.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT users.user_id as user_id, events.description as description, events.date as date, pets.name
                        FROM users JOIN events ON users.id=events.user_id
                        JOIN pets ON events.pet_id=pets.id;""")
    users = cursor.fetchall()
    return users


if __name__ == "__main__":
    get_users()
    #create_table()


