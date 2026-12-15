import sqlite3

con=sqlite3.connect("practice.db")
cur=con.cursor()

cur.execute("CREATE TABLE movie(name,year,rating)")
cur.execute("""
    INSERT INTO movie VALUES
        ('Monty Python and the Holy Grail', 1975, 8.2),
        ('And Now for Something Completely Different', 1971, 7.5)
""")

#res = cur.execute("SELECT name FROM movie")
#res.fetchone()

res = cur.execute("SELECT * FROM movie")
print(res.fetchall())