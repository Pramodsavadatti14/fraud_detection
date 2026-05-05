from flask import Flask, render_template, request, redirect, flash, session, send_file
import random
import pandas as pd
from collections import defaultdict

from config import SECRET_KEY
from models.db import db, User, Transaction
from fraud.fraud_logic import detect_fraud

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.secret_key = SECRET_KEY

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            flash("All fields required", "danger")
            return redirect("/")

        user = User.query.filter_by(username=username).first()

        if user and user.password == password:
            session['user'] = username
            return redirect("/dashboard")
        else:
            flash("Invalid credentials", "danger")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            flash("All fields required", "danger")
            return redirect("/register")

        if User.query.filter_by(username=username).first():
            flash("User already exists", "danger")
            return redirect("/register")

        db.session.add(User(username=username, password=password))
        db.session.commit()

        flash("Account created", "success")
        return redirect("/")

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


@app.route("/export")
def export():
    transactions = Transaction.query.all()

    data = [{
        "ID": t.id,
        "Amount": t.amount,
        "Location": t.location,
        "Fraud": t.is_fraud,
        "Time": t.timestamp
    } for t in transactions]

    df = pd.DataFrame(data)
    file = "transactions.xlsx"
    df.to_excel(file, index=False)

    return send_file(file, as_attachment=True)


@app.route("/dashboard")
def dashboard():
    if 'user' not in session:
        return redirect("/")

    transactions = Transaction.query.order_by(Transaction.id.desc()).all()

    fraud_count = sum(1 for t in transactions if t.is_fraud)
    safe_count = len(transactions) - fraud_count

    # FIX: Always give at least some data for graph
    trend = {}
    for t in transactions:
        day = t.timestamp.strftime("%d-%m")
        trend[day] = trend.get(day, 0) + 1

    # fallback if empty
    if not trend:
        trend = {"Today": 0}

    return render_template(
        "dashboard.html",
        transactions=transactions,
        fraud_count=fraud_count,
        safe_count=safe_count,
        trend_labels=list(trend.keys()),
        trend_values=list(trend.values())
    )

@app.route("/export_fraud")
def export_fraud():
    import pandas as pd
    from flask import send_file
    from models.db import Transaction

    # Get only fraud transactions
    fraud_transactions = Transaction.query.filter_by(is_fraud=True).all()

    data = []
    for txn in fraud_transactions:
        data.append({
            "ID": txn.id,
            "Amount": txn.amount,
            "Location": txn.location,
            "Fraud": txn.is_fraud,
            "Timestamp": txn.timestamp
        })

    df = pd.DataFrame(data)

    file_path = "fraud_transactions.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)
@app.route("/api/data")
def get_data():

    # 🔥 ALL DATA (for count)
    all_txns = Transaction.query.all()

    fraud_count = sum(1 for t in all_txns if t.is_fraud)
    safe_count = len(all_txns) - fraud_count

    # 🔥 LAST 20 FOR GRAPH
    transactions = Transaction.query.order_by(Transaction.id.desc()).limit(20).all()

    return {
        "fraud": fraud_count,
        "safe": safe_count,
        "labels": [t.id for t in transactions[::-1]],
        "values": [t.amount for t in transactions[::-1]],

        "locations": [
            {
                "lat": t.lat,
                "lng": t.lng,
                "amount": t.amount,
                "fraud": t.is_fraud
            }
            for t in transactions
        ]
    }
if __name__ == "__main__":
    app.run(debug=True)