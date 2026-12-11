numbers_count = int(input())
different_numbers = {int(input()) for _ in range(numbers_count)} # множество
print(len(different_numbers))
