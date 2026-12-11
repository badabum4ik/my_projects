num = int(input())

if num < 0:
    print(False)
else:
    original = num
    reversed_number = 0
    while num > 0:
        reversed_number = reversed_number * 10 + num % 10
        num //= 10
    print(original == reversed_number)