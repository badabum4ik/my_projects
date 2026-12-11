import json
from pathlib import Path


ERROR_MESSAGE = "Invalid input"


def validate_movies(movies):
    if not isinstance(movies, list): # проверка на список
        raise ValueError

    previous_year = None
    for movie in movies:
        if not isinstance(movie, dict): # проверка на словарь 
            raise ValueError
        if not isinstance(movie.get("title"), str):
            raise ValueError
        year = movie.get("year")
        if isinstance(year, bool) or not isinstance(year, int):
            raise ValueError
        if previous_year is not None and year < previous_year:
            raise ValueError
        previous_year = year


def merge_movies(first_list, second_list):
    merged = []
    first_index = 0
    second_index = 0

    while first_index < len(first_list) and second_index < len(second_list):
        if first_list[first_index]["year"] <= second_list[second_index]["year"]:
            merged.append(first_list[first_index])
            first_index += 1
        else:
            merged.append(second_list[second_index])
            second_index += 1

    # дописываем хвосты после цикла
    merged.extend(first_list[first_index:])
    merged.extend(second_list[second_index:])
    return merged


def main():
    input_path = Path(__file__).with_name("input.txt")
    try:
        text = input_path.read_text(encoding="utf-8")
    except OSError:
        print(ERROR_MESSAGE)
        return

    if not text.strip():
        print("Empty file")
        return

    try:
        data = json.loads(text)
        if not isinstance(data, dict) or "list1" not in data or "list2" not in data:
            raise ValueError
        first_list = data["list1"]
        second_list = data["list2"]
        validate_movies(first_list)
        validate_movies(second_list)
    except (json.JSONDecodeError, ValueError):
        print(ERROR_MESSAGE)
        return

    result = {"list0": merge_movies(first_list, second_list)}
    print(json.dumps(result, indent=2, ensure_ascii=False)) # вывести строку в формате json с отступом 
                                                            # в 2 пробела для вложенных элементов, ensure_ascii для читаемости не ASCII символов

if __name__ == "__main__":
    main()
