from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Database connection
def get_db():
    return sqlite3.connect("ads.db")


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Login page
@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        name = request.form["name"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE name=?", (name,))
        user = cursor.fetchone()

        conn.close()

        if user:
            return redirect("/dashboard/" + name)
        else:
            return "User not found"

    return render_template("login.html")


# Register page
@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        interest = request.form["interest"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users(name,interest) VALUES (?,?)",
            (name,interest)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard/" + name)

    return render_template("register.html")


# Dashboard page
@app.route("/dashboard/<name>")
def dashboard(name):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT interest FROM users WHERE name=?", (name,))
    result = cursor.fetchone()

    if result:
        interest = result[0]

        cursor.execute("SELECT ad FROM ads WHERE category=?", (interest,))
        ads = cursor.fetchall()

        ads_list = [ad[0] for ad in ads]

    else:
        ads_list = []

    conn.close()

    return render_template("dashboard.html", ads=ads_list)


if __name__ == "__main__":
    app.run(debug=True)