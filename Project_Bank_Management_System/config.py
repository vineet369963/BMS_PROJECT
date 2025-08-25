import mysql.connector

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",       # change if your MySQL username is different
        password="vr369",       # put your MySQL password here
        database="bank_db"
    )
