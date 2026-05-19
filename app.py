from flask import Flask, render_template, request, redirect, session
import mysql.connector
import random

app = Flask(__name__)
app.secret_key = "banksecret"

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Ahmadarif1122"
)

cursor = mydb.cursor()


cursor.execute("CREATE DATABASE IF NOT EXISTS khyber_bank")
cursor.execute("USE khyber_bank")


cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts(
    account_number INT PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    password VARCHAR(50),
    account_type VARCHAR(20),
    balance FLOAT
)
""")

mydb.commit()



@app.route("/")
def home():
    return render_template("login.html")



@app.route("/signup")
def signup():
    return render_template("signup.html")



@app.route("/create", methods=["POST"])
def create():

    name = request.form["name"]
    age = request.form["age"]
    password = request.form["password"]
    account_type = request.form["account_type"]
    balance = request.form["balance"]

    acc_no = random.randint(100000, 999999)

    cursor.execute(
        "INSERT INTO accounts VALUES (%s,%s,%s,%s,%s,%s)",
        (acc_no, name, age, password, account_type, balance)
    )

    mydb.commit()

    return f"""
<h1>Account Created Successfully</h1>
<h2>Your Account Number: {acc_no}</h2>
<a href='/'>Login Now</a>
"""


@app.route("/login", methods=["POST"])
def login():

    acc_no = request.form["account_number"]
    password = request.form["password"]

    cursor.execute(
        "SELECT * FROM accounts WHERE account_number=%s AND password=%s",
        (acc_no, password)
    )

    user = cursor.fetchone()

    if user:
        session["user"] = user[0]
        return redirect("/dashboard")

    return "<h1>Invalid Login</h1>"


    # 
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    cursor.execute(
        "SELECT * FROM accounts WHERE account_number=%s",
        (session["user"],)
    )

    user = cursor.fetchone()

    return render_template("dashboard.html", user=user)


   
@app.route("/deposit")
def deposit_page():
    return render_template("deposit.html")


@app.route("/deposit_money", methods=["POST"])
def deposit_money():

    amount = float(request.form["amount"])

    cursor.execute(
        "UPDATE accounts SET balance = balance + %s WHERE account_number=%s",
        (amount, session["user"])
    )

    mydb.commit()

    return redirect("/dashboard")



@app.route("/withdraw")
def withdraw_page():
    return render_template("withdraw.html")


@app.route("/withdraw_money", methods=["POST"])
def withdraw_money():

    amount = float(request.form["amount"])

    cursor.execute(
        "SELECT balance FROM accounts WHERE account_number=%s",
        (session["user"],)
    )

    balance = cursor.fetchone()[0]

    if amount > balance:
        return "<h1>Insufficient Balance</h1>"

    cursor.execute(
        "UPDATE accounts SET balance = balance - %s WHERE account_number=%s",
        (amount, session["user"])
    )

    mydb.commit()

    return redirect("/dashboard")


  
@app.route("/send")
def send():
    return render_template("send_money.html")



@app.route("/send_money", methods=["POST"])
def send_money():

    receiver = request.form["receiver"]
    amount = float(request.form["amount"])

    cursor.execute(
        "SELECT * FROM accounts WHERE account_number=%s",
        (receiver,)
    )

    rec = cursor.fetchone()

    if not rec:
        return "<h1>Receiver Not Found</h1>"

    cursor.execute(
        "SELECT balance FROM accounts WHERE account_number=%s",
        (session["user"],)
    )

    balance = cursor.fetchone()[0]

    if amount > balance:
        return "<h1>Insufficient Balance</h1>"


    cursor.execute(
        "UPDATE accounts SET balance=balance-%s WHERE account_number=%s",
        (amount, session["user"])
    )


    cursor.execute(
        "UPDATE accounts SET balance=balance+%s WHERE account_number=%s",
        (amount, receiver)
    )

    mydb.commit()

    return redirect("/dashboard")


@app.route("/account_info")
def account_info():

    cursor.execute(
        "SELECT * FROM accounts WHERE account_number=%s",
        (session["user"],)
    )

    user = cursor.fetchone()

    return render_template("account_info.html", user=user)



@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# RUN SERVER
if __name__ == "__main__":
    app.run(debug=True)