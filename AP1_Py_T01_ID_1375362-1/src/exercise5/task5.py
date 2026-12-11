def parse_real_number(text):
    text = text.strip()
    if not text:
        raise ValueError

    position = 0
    sign = 1
    if text[position] in "+-":
        if text[position] == "-":
            sign = -1
        position += 1

    integer_part = 0
    fraction_part = 0
    fraction_divisor = 1
    digits_count = 0

    while position < len(text) and "0" <= text[position] <= "9":
        integer_part = integer_part * 10 + ord(text[position]) - ord("0")
        position += 1
        digits_count += 1

    if position < len(text) and text[position] == ".":
        position += 1
        while position < len(text) and "0" <= text[position] <= "9":
            fraction_part = fraction_part * 10 + ord(text[position]) - ord("0")
            fraction_divisor *= 10
            position += 1
            digits_count += 1

    if digits_count == 0:
        raise ValueError

    exponent = 0
    exponent_sign = 1
    if position < len(text) and text[position] in "eE":
        position += 1
        if position < len(text) and text[position] in "+-":
            if text[position] == "-":
                exponent_sign = -1
            position += 1

        exponent_digits = 0
        while position < len(text) and "0" <= text[position] <= "9":
            exponent = exponent * 10 + ord(text[position]) - ord("0")
            position += 1
            exponent_digits += 1
        if exponent_digits == 0:
            raise ValueError

    if position != len(text):
        raise ValueError

    number = integer_part + fraction_part / fraction_divisor
    return sign * number * 10 ** (exponent_sign * exponent)


def main():
    try:
        number = parse_real_number(input())
    except (ValueError, OverflowError):
        print("Invalid input")
        return

    print(f"{number * 2:.3f}")


if __name__ == "__main__":
    main()
