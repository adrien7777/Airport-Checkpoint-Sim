import os, psycopg

conn = psycopg.connect(

    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host="localhost",

)

with conn.cursor() as cur:

    cur.execute('SELECT 1;')
    print(cur.fetchone())