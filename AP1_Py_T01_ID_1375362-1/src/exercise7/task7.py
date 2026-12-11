rows_count, columns_count = map(int, input().split())
best_coins = [0] * columns_count

for row in range(rows_count):
    coins = list(map(int, input().split()))
    for column in range(columns_count):
        from_above = best_coins[column] if row > 0 else -1
        from_left = best_coins[column - 1] if column > 0 else -1
        if row == 0 and column == 0:
            best_coins[column] = coins[column]
        else:
            best_coins[column] = coins[column] + max(from_above, from_left)

print(best_coins[-1])
