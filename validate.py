
from math import trunc

def validate_card(number):

    is_valid = True if checkSum(number) and len(str(number)) >= 13 else False
    if is_valid:
        #check
    else:
        #check print("Invalid Card Number")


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


def check_bank(number):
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
