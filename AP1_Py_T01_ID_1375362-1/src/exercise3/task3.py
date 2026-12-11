from pathlib import Path

def is_square(matrix, start_row, start_col):
    stack = [(start_row, start_col)]  # клетки, которые еще нужно обработать
    matrix[start_row][start_col] = 0

    cells = []  # список клеток фигуры

    while stack:
        row, col = stack.pop()
        cells.append((row, col))

        for new_row, new_col in (
            (row - 1, col),
            (row + 1, col),
            (row, col - 1),
            (row, col + 1),
        ):
            if (
                0 <= new_row < len(matrix)
                and 0 <= new_col < len(matrix)
                and matrix[new_row][new_col] == 1
            ):
                matrix[new_row][new_col] = 0
                stack.append((new_row, new_col))

    if len(cells) == 1:
        return None

    rows = [row for row, col in cells] # список всех координат, где есть клетки фигуры
    cols = [col for row, col in cells]

    height = max(rows) - min(rows) + 1
    width = max(cols) - min(cols) + 1

    return height == width and len(cells) == height * width


input_path = Path(__file__).with_name("input.txt")
with open(input_path) as file:
    matrix = [list(map(int, line.split())) for line in file]

squares = 0
circles = 0

for row in range(len(matrix)):
    for col in range(len(matrix[row])):
        if matrix[row][col] == 1:
            result = is_square(matrix, row, col)

            if result is None:
                continue

            if result:
                squares += 1
            else:
                circles += 1

print(squares, circles)