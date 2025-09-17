import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, jsonify, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd, checkSum, checkBank, getIndex
from datetime import datetime
from math import floor
# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")
Results = []
User = []

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    current_user_stocks = db.execute("SELECT * FROM stocks_bought WHERE user_id = ?", User[0]['id'])

    if current_user_stocks:
        stocks_own = db.execute("SELECT symbol FROM stocks_bought WHERE user_id = ?", User[0]['id'])
        live_stocks_prices = []

        for stock in stocks_own:
            stock_info = lookup(stock['symbol'])
            live_stocks_prices.append( {'symbol': stock['symbol'], 'price': stock_info['price']} )

        max_shares = db.execute('SELECT MAX(amount) as max FROM stocks_bought WHERE user_id = ?', User[0]['id'])[0]['max']
        symbol_with_most_shares = db.execute("SELECT symbol FROM stocks_bought WHERE amount = ?", max_shares)[0]['symbol']

        price_holding = 0
        for i in live_stocks_prices:
            if i['symbol'] == symbol_with_most_shares:
                price_holding = i['price']

        total_max_shares = price_holding * max_shares

        total = 0
        for stock in live_stocks_prices:
            amount = db.execute('SELECT amount FROM stocks_bought WHERE symbol=? AND user_id=?', stock['symbol'], User[0]['id'])[0]['amount']
            total += (amount * stock['price'])

        index_table = db.execute("SELECT id, symbol, price, company, amount FROM stocks_bought WHERE user_id = ?", User[0]['id'])

        for i, data in enumerate(index_table):
            data.update(live_stocks_prices[i])

        return render_template("index.html", max_shares=max_shares, symbol_with_most_shares=symbol_with_most_shares, total_max_shares=total_max_shares, total = total, index_table = index_table, user=User)
    else:
        return render_template("index.html", user=User)


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""

    stocks = db.execute("SELECT * FROM stocks_records WHERE user_id = ?", User[0]['id'])

    if stocks:
        return render_template("history.html", display = "table", stocks=stocks[0:10], user=User)
    else:
        return render_template("history.html", display = "none", message='You have no transactions! Go ahead and buy or sell stocks!',  user=User)


@app.route("/records/<data>/<start>/<end>")
@login_required
def records(data, start, end):
    query = data
    stocks = []
    start = int(start)
    end = int(end)

    if query == 'purchase':

        stockFromQuery = db.execute('SELECT * FROM stocks_records WHERE user_id = ? AND type = ?', User[0]['id'], query)
        stocks = getIndex(stockFromQuery, start, end)
    elif query == 'sale':

        stockFromQuery = db.execute('SELECT * FROM stocks_records WHERE user_id = ? AND type = ?', User[0]['id'], query)
        stocks = getIndex(stockFromQuery, start, end)
    else:

        stockFromQuery = db.execute('SELECT * FROM stocks_records WHERE user_id = ?', User[0]['id'])
        stocks = getIndex(stockFromQuery, start, end)

    return jsonify(stocks)


@app.route("/pages/<data>")
@login_required
def records_page(data):
    query = data
    stocks = []

    if query == "purchase" or query == "sale":
        stocks = db.execute("SELECT * FROM stocks_records WHERE user_id = ? AND type = ?", User[0]['id'], query)
    else:
        stocks = stocks = db.execute("SELECT * FROM stocks_records WHERE user_id = ?", User[0]['id'])

    stocks_length = len(stocks)
    if stocks_length > 10:
        pages = floor(stocks_length / 10) + 1
        return jsonify({"data": stocks, "pages": pages, "pageable": True})
    else:
        return jsonify({"data": stocks, "pages": 1, "pageable": False})


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        User.append(rows[0])
        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()
    User.clear()
    # Redirect user to login form
    return redirect("/login")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""

    if request.method == "POST":

        symbol = request.form.get("symbol")
        if not symbol:
            print("apology")
            return apology("Must have a quote for search!")

        quote = lookup(symbol)

        if quote == None:
            return render_template("quote.html", message="No results for this quote! Try another!", user=User)
        else:
            Results.append(quote)

        return render_template("quote.html", message="Search Results", results=Results, display="display", user=User)
    else:
        Results.clear()
        return render_template("quote.html", user=User)


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""

    if request.method == "POST":
        #register username
        username = request.form.get("username")
        user = db.execute("SELECT username FROM users WHERE username = ?", username)

        if user:
            return apology("invalid username")

        #register password

        user_password = request.form.get("password")
        repeated_password = request.form.get("repeat-password")

        if not user_password == repeated_password:
            return apology("passwords are not the same")

        user_password = generate_password_hash(user_password)
        db.execute("INSERT INTO users (username, hash) VALUES (?,?)", username, user_password)
        return render_template("login.html", loggedIn="You've been successfully registered")

    else:
        return render_template("register.html")


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":

        buy = request.form.get("buy")
        amount = request.form.get("amount")

        if amount:
            if int(amount) < 1:
                return render_template("buy.html", message="Must buy a minimun of 1 stock", user=User)

        if buy:

            buy_stock = lookup(buy)
            if User[0]['cash'] >= buy_stock['price']:

                date = datetime.now()
                total = int(amount) * buy_stock['price']
                db.execute("INSERT INTO stocks_bought (symbol, price, company, amount, total, date, user_id) VALUES (?,?,?,?,?,?,?)", buy_stock['symbol'], buy_stock['price'], buy_stock['name'], int(amount), total, date, User[0]['id'])

                User[0]['cash'] -= total
                db.execute("UPDATE users SET cash = ? WHERE id = ?", User[0]['cash'],  User[0]['id'])

                db.execute(
                        "INSERT INTO stocks_records (symbol, company, type, price, amount, total, date, user_id) VALUES(?,?,?,?,?,?,?,?)",
                        buy_stock['symbol'], buy_stock['name'], 'purchase', buy_stock['price'], int(amount), total, date, User[0]['id']
                       )

                return render_template("buy.html", message="Stock purchase completed succesfully!", user=User)
            return render_template("buy.html", message="No enough cash for stock purchase", user=User)

        symbol = request.form.get("symbol")
        if not symbol:
            return render_template("buy.html", message="Must Have a Stock", user=User)

        result = lookup(symbol)
        if result == None:
            return render_template("buy.html", message="This stock can't be found", user=User)
        else:
            return render_template("buy.html", message="Results", result=result, display="display", user=User)

    else:
        return render_template("buy.html", user=User)


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""

    symbols = db.execute("SELECT symbol FROM stocks_bought WHERE user_id = ?", User[0]['id'])

    if request.method == "POST":

        stock_sale = request.form.get("sell")
        if stock_sale:
            sale_amount = int(request.form.get("amount"))

            if sale_amount < 1:
                return  render_template("sell.html",message="Must have a minimum of 1 stock", user=User, symbols=symbols)

            user_stock  = db.execute("SELECT * FROM stocks_bought WHERE symbol = ? AND user_id = ?", stock_sale, User[0]['id'])[0]
            if sale_amount > user_stock["amount"]:
                return  render_template("sell.html",message=f"You only own {user_stock["amount"]} stock for this sale", user=User, symbols=symbols)

            stock_current_price = lookup(stock_sale)['price']
            total_sale = stock_current_price * sale_amount

            user_cash = db.execute("SELECT cash FROM users WHERE id = ?", User[0]['id'])

            updated_cash = user_cash[0]['cash'] + total_sale
            db.execute("UPDATE users SET cash = ? WHERE id = ?", updated_cash, User[0]['id'])

            db.execute(
                        "INSERT INTO stocks_records (symbol, company, type, price, amount, total, date, user_id) VALUES(?,?,?,?,?,?,?,?)",
                        stock_sale, user_stock['company'], "sale", stock_current_price, sale_amount, total_sale, datetime.now(), User[0]['id']
                       )

            User[0]['cash'] += total_sale

            if sale_amount == user_stock['amount']:

                db.execute("DELETE FROM stocks_bought WHERE user_id = ? AND symbol = ?", User[0]['id'], stock_sale)
                return render_template("sell.html", message=f"Sale have been successfull! You added {total_sale}$ to your cash! All stocks for {stock_sale} sold!",user=User, symbols=symbols)
            elif sale_amount < user_stock['amount']:

                updated_amount = user_stock['amount'] - sale_amount
                updated_total = user_stock['price'] * updated_amount
                db.execute("UPDATE stocks_bought SET amount = ?, total = ? WHERE user_id = ? AND symbol = ?", updated_amount, updated_total, User[0]["id"], stock_sale)
                return render_template("sell.html", message=f"Sale have been successfull! You added {total_sale}$ to your cash!",user=User, symbols=symbols)

        #checking for empty input
        symbol = request.form.get("symbol")
        if not symbol:
            return render_template("sell.html",message="Must input a stock", user=User, symbols=symbols)

        #checking if stocks is valid (exists)
        lookup_stock = lookup(symbol)
        if lookup_stock == None:
            return render_template("sell.html", message="Invalid stock",user=User, symbols=symbols)

        user_stocks = db.execute("SELECT symbol FROM stocks_bought WHERE user_id = ?", User[0]['id'])

        #check stocks

        if not any(symbol.upper() == stock['symbol'] for stock in user_stocks):
            return render_template("sell.html",message="You don't own this stock currently!", user=User, symbols=symbols)

        stock_price = lookup_stock["price"]
        stock = db.execute("SELECT * FROM stocks_bought WHERE symbol = ? AND user_id = ?", symbol.upper(), User[0]['id'])[0]

        if stock:
            return render_template("sell.html", stock=stock, stock_price=stock_price, display="display",message="Your stock", user=User, symbols=symbols)

    else:
        return render_template("sell.html", symbols=symbols, user=User)




@app.route("/cash", methods=['GET', 'POST'])
@login_required
def cashup():
    amount = int(request.form["amount"])
    credit_card_number = int(request.form.get("card-number"))

    is_valid = True if checkSum(credit_card_number) and len(str(credit_card_number)) >= 13 else False

    if not is_valid == True:
        return jsonify({"message":" Your card is not valid", "valid": False})

    bank = checkBank(credit_card_number)
    current_cash = db.execute("SELECT cash FROM users WHERE id = ?", User[0]["id"])[0]['cash']
    updated_cash = current_cash + amount
    User[0]["cash"] = updated_cash
    db.execute("UPDATE users SET cash = ? WHERE id = ?", updated_cash, User[0]["id"])

    return jsonify({"bank": bank, "cash": amount, "total": updated_cash, "valid": True})


if __name__ == "__main__":
    app.run(debug=True)
