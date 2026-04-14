from dotenv import load_dotenv
import mysql.connector,os
load_dotenv()

def get_db():
    return mysql.connector.connect(
        host=os.getenv("db_host"),
        user=os.getenv("db_user"),
        database=os.getenv("db_name"),
        password=os.getenv("db_password"),
    )