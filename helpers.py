import requests

from math import trunc
from flask import redirect, render_template, session
from functools import wraps


def apology(message, code=400):
    """Render message as an apology to user."""

    def escape(s):
        """
        Escape special characters.

        https://github.com/jacebrowning/memegen#special-characters
        """
        for old, new in [
            ("-", "--"),
            (" ", "-"),
            ("_", "__"),
            ("?", "~q"),
            ("%", "~p"),
            ("#", "~h"),
            ("/", "~s"),
            ('"', "''"),
        ]:
            s = s.replace(old, new)
        return s

    return render_template("apology.html", top=code, bottom=escape(message)), code


def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


def lookup(symbol):
    """Look up quote for symbol."""
    url = f"https://finance.cs50.io/quote?symbol={symbol.upper()}"
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an error for HTTP error responses
        quote_data = response.json()
        return {
            "name": quote_data["companyName"],
            "price": quote_data["latestPrice"],
            "symbol": symbol.upper()
        }
    except requests.RequestException as e:
        print(f"Request error: {e}")
    except (KeyError, ValueError) as e:
        print(f"Data parsing error: {e}")
    return None


def usd(value):
    """Format value as USD."""
    return f"${value:,.2f}"


def checkSum(number):
    sum2 = number
    sum1 = trunc(number / 10)
    count = 0
    count2 = 0

    #Calculate sum of multiplying every other digit by 2, starting with second-to-last digit
    while sum1 > 0:
        n = sum1 % 10
        sumFactor = n * 2

        if sumFactor >= 10:
            aux = sumFactor
            sumFactor = aux % 10
            count += sumFactor

            sumFactor = trunc(aux/10)
            count += sumFactor
            sum1 = trunc(sum1 / 100)
        else:
            count += sumFactor
            sum1 = trunc(sum1 / 100)

    #Calculate sum of every other digit that weren't multiplied by 2
    while sum2 > 0:
        n = sum2 % 10
        count2 += n
        sum2 = trunc(sum2/100)

    #Check if the card is valid
    if (count + count2) % 10 == 0:
        return True
    else:
        return False


def checkBank(number):
    str_number = str(number)
    digits = len(str_number)

    if digits == 13 or digits == 16:

        if int(str_number[0]) == 4:
            return "VISA"

        elif int(str_number[0:2]) >= 51 or int(str_number[0:2]) <= 55 or int(str_number[0:2]) == 22 :
            return "MasterCard"

    if digits == 15:
        if int(str_number[0:2]) == 34 or int(str_number[0:2]) == 37:
            return "AMEX"


def getIndex(arr, start, end):
    length = len(arr)
    stocks = []

    if length >=  start and end <= length:
        stocks = arr[start:end]
    else:
        stocks = arr[start:length]
        
    return stocks
