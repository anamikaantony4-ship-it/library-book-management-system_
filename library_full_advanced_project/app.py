
from flask import Flask, render_template, request, redirect, session
import mysql.connector
from datetime import date, timedelta

app = Flask(__name__)
app.secret_key = "secret"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="a_n_u_123",
    database="library_db"
)
cursor = db.cursor(buffered=True)


@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        cursor.execute(
            "SELECT username, role FROM users WHERE username=%s AND password=%s",
            (u,p)
        )
        r = cursor.fetchone()

        print("LOGIN:", r)   # DEBUG

        if r:
            session["username"] = r[0]
            session["role"] = r[1]

            if r[1] == "admin":
                return redirect("/dashboard")
            else:
                return redirect("/user")

        return "Invalid username or password"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM books")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM books WHERE status='Available'")
    available = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM books WHERE status='Issued'")
    issued = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(fine) FROM issued_books")
    fine = cursor.fetchone()[0] or 0

    return render_template("dashboard.html", books=books, total=total,
                           available=available, issued=issued, fine=fine)

from mysql.connector import IntegrityError

@app.route("/add", methods=["POST"])
def add():
    try:
        cursor.execute(
            "INSERT INTO books (id,name,author,publisher,category,status) VALUES (%s,%s,%s,%s,%s,'Available')",
            (request.form["id"], request.form["name"],
             request.form["author"], request.form["publisher"],
             request.form["category"])
        )
        db.commit()
    except IntegrityError:
        return "Book ID already exists!"

    return redirect("/dashboard")

@app.route("/issue", methods=["POST"])
def issue():
    today = date.today()
    due = today + timedelta(days=7)
    cursor.execute("INSERT INTO issued_books(book_id,student,issue_date,due_date) VALUES(%s,%s,%s,%s)",
    (request.form["id"], request.form["student"], today, due))
    cursor.execute("UPDATE books SET status='Issued' WHERE id=%s",(request.form["id"],))
    db.commit()
    return redirect("/dashboard")

@app.route("/return", methods=["POST"])
def ret():
    today = date.today()
    cursor.execute("SELECT issue_id,due_date FROM issued_books WHERE book_id=%s AND return_date IS NULL",
    (request.form["id"],))
    r = cursor.fetchone()
    if r:
        issue_id, due = r
        fine = 0
        if today > due:
            fine = (today-due).days * 5
        cursor.execute("UPDATE issued_books SET return_date=%s,fine=%s WHERE issue_id=%s",
        (today, fine, issue_id))
        cursor.execute("UPDATE books SET status='Available' WHERE id=%s",(request.form["id"],))
        db.commit()
    return redirect("/dashboard")

@app.route("/history")
def history():
    cursor.execute("SELECT * FROM issued_books")
    return render_template("history.html", data=cursor.fetchall())
@app.route("/logout")
def logout():
    session.clear()   # remove all session data
    return redirect("/")
@app.route("/user")
def user_dashboard():
    if session.get("role") != "user":
        return redirect("/")

    search = request.args.get("search", "")
    sort = request.args.get("sort", "")

    query = "SELECT * FROM books WHERE status='Available'"
    params = []

    if search:
        query += " AND (id LIKE %s OR name LIKE %s OR author LIKE %s OR category LIKE %s)"
        params = [f"%{search}%"] * 4

    if sort == "name":
        query += " ORDER BY name"
    elif sort == "author":
        query += " ORDER BY author"
    elif sort == "category":
        query += " ORDER BY category"

    cursor.execute(query, params)
    books = cursor.fetchall()

    return render_template("user.html", books=books, search=search, sort=sort)

@app.route("/delete/<book_id>")
def delete(book_id):
    cursor.execute("DELETE FROM books WHERE id=%s", (book_id,))
    db.commit()
    return redirect("/dashboard")



if __name__ == "__main__":

    app.run(debug=True)

