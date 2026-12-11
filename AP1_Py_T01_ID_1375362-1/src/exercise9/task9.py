# схема Горнера

degree_text, point_text = input().split()
degree = int(degree_text)
point = float(point_text)
coefficients = [float(input()) for _ in range(degree + 1)]

polynomial_value = coefficients[0] # значение многочлена
derivative_value = 0.0 # значение производной
for coefficient in coefficients[1:]:
    derivative_value = derivative_value * point + polynomial_value
    polynomial_value = polynomial_value * point + coefficient

print(f"{derivative_value:.3f}")
