import sys


ERROR_MESSAGE = "Invalid input"


def main():
    try:
        first_line = sys.stdin.readline().split()
        if len(first_line) != 2:
            raise ValueError
        machines_count, required_time = map(int, first_line)
        if machines_count < 2 or required_time <= 0:
            raise ValueError

        machines_by_year = {}
        minimum_cost = None

        for _ in range(machines_count):
            parts = sys.stdin.readline().split()
            if len(parts) != 3:
                raise ValueError
            year, cost, working_time = map(int, parts)
            if year <= 0 or cost <= 0 or working_time <= 0:
                raise ValueError

            machines_by_time = machines_by_year.setdefault(year, {}) # в словаре machines_by_year найди значения по ключу year, setdefault возвращает ссылку, а не копию
            complementary_time = required_time - working_time

            if complementary_time in machines_by_time:
                total_cost = cost + machines_by_time[complementary_time]
                if minimum_cost is None or total_cost < minimum_cost:
                    minimum_cost = total_cost

            if (
                working_time not in machines_by_time
                or cost < machines_by_time[working_time]
            ):
                machines_by_time[working_time] = cost
    except ValueError:
        print(ERROR_MESSAGE)
        return

    if minimum_cost is None:
        print(ERROR_MESSAGE)
    else:
        print(minimum_cost)


if __name__ == "__main__":
    main()