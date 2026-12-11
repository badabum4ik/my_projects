try:
    n = int(input())
    if n <= 0:
        raise ValueError
except ValueError:
    print("Natural number was expected")
else:
    row = [1]
    for _ in range(n):
        print(*row)
        row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]