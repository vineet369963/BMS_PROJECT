from flask import Flask, render_template, request, redirect, url_for, session
from config import get_db

app = Flask(__name__)
app.secret_key = "supersecretkey"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        db.close()

        if user:
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        else:
            return "❌ Invalid credentials!"
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT balance FROM accounts WHERE user_id=%s", (session["user_id"],))
    account = cursor.fetchone()
    db.close()

    balance = account["balance"] if account else 0
    return render_template("dashboard.html", balance=balance)

@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        amount = float(request.form["amount"])
        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE accounts SET balance = balance + %s WHERE user_id=%s", (amount, session["user_id"]))
        cursor.execute("INSERT INTO transactions (account_id, type, amount) VALUES ((SELECT id FROM accounts WHERE user_id=%s),'deposit',%s)", (session["user_id"], amount))
        db.commit()
        db.close()
        return redirect(url_for("dashboard"))
    return render_template("deposit.html")

@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        amount = float(request.form["amount"])
        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE accounts SET balance = balance - %s WHERE user_id=%s", (amount, session["user_id"]))
        cursor.execute("INSERT INTO transactions (account_id, type, amount) VALUES ((SELECT id FROM accounts WHERE user_id=%s),'withdraw',%s)", (session["user_id"], amount))
        db.commit()
        db.close()
        return redirect(url_for("dashboard"))
    return render_template("withdraw.html")

@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        to_user = request.form["to_user"]
        amount = float(request.form["amount"])

        db = get_db()
        cursor = db.cursor()

        # subtract from sender
        cursor.execute("UPDATE accounts SET balance = balance - %s WHERE user_id=%s", (amount, session["user_id"]))
        # add to receiver
        cursor.execute("UPDATE accounts SET balance = balance + %s WHERE user_id=(SELECT id FROM users WHERE username=%s)", (amount, to_user))
        # add transaction record
        cursor.execute("INSERT INTO transactions (account_id, type, amount) VALUES ((SELECT id FROM accounts WHERE user_id=%s),'transfer',%s)", (session["user_id"], amount))
        db.commit()
        db.close()
        return redirect(url_for("dashboard"))
    return render_template("transfer.html")

@app.route("/statement")
def statement():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT t.type, t.amount, t.timestamp FROM transactions t JOIN accounts a ON t.account_id=a.id WHERE a.user_id=%s ORDER BY t.timestamp DESC", (session["user_id"],))
    transactions = cursor.fetchall()
    db.close()
    return render_template("statement.html", transactions=transactions)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
