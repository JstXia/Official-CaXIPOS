import pymysql

def get_conn():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="caxipos",
        cursorclass=pymysql.cursors.DictCursor
    )
