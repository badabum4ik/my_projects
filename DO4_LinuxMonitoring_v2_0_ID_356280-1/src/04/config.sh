#!/usr/bin/env bash

# Значения HTTP-кодов, используемых при генерации логов:
#
# 200 OK
# Запрос успешно выполнен.
#
# 201 Created
# Запрос успешно выполнен, и в результате был создан новый ресурс.
#
# 400 Bad Request
# Сервер не может обработать запрос из-за некорректного синтаксиса запроса.
#
# 401 Unauthorized
# Для получения ресурса требуется аутентификация пользователя.
#
# 403 Forbidden
# Сервер понял запрос, но отказывается его выполнять из-за отсутствия прав.
#
# 404 Not Found
# Запрашиваемый ресурс не найден на сервере.
#
# 500 Internal Server Error
# На сервере произошла внутренняя ошибка при обработке запроса.
#
# 501 Not Implemented
# Сервер не поддерживает функциональность,
# необходимую для выполнения данного запроса.
#
# 502 Bad Gateway
# Сервер, работающий как шлюз или прокси,
# получил некорректный ответ от вышестоящего сервера.
#
# 503 Service Unavailable
# Сервер временно не может обработать запрос,
# например из-за перегрузки или технических работ.

readonly -a STATUS_CODES=(
    200
    201
    400
    401
    403
    404
    500
    501
    502
    503
)

readonly -a METHODS=(
    GET
    POST
    PUT
    PATCH
    DELETE
)

readonly -a HTTP_VERSIONS=(
    HTTP/1.1
    HTTP/2.0
)

# Реалистичные URL запросы
readonly -a URLS=(
    "/"
    "/index.html"
    "/login"
    "/logout"
    "/register"
    "/about"
    "/contact"
    "/products"
    "/products/42"
    "/catalog?page=2"
    "/search?q=nginx"
    "/api/users"
    "/api/users/17"
    "/api/orders"
    "/api/v1/status"
    "/images/logo.png"
    "/assets/app.css"
    "/assets/app.js"
    "/favicon.ico"
)

# Полные реалистичные User-Agent
readonly -a USER_AGENTS=(

    # Mozilla / Firefox
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"

    # Google Chrome
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"

    # Opera
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 OPR/112.0.0.0"

    # Safari
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Safari/605.1.15"

    # Internet Explorer
    "Mozilla/5.0 (Windows NT 6.1; Trident/7.0; rv:11.0) like Gecko"

    # Microsoft Edge
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36 Edg/127.0.0.0"

    # Crawler / Bot
    "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"

    # Library / Network tool
    "curl/8.5.0"
)

# Referer является частью стандартного nginx combined format
# "-" означает, что страница была открыта напрямую
readonly -a REFERERS=(
    "-"
    "https://www.google.com/"
    "https://www.bing.com/"
    "https://example.com/"
    "https://example.com/products"
    "https://example.com/catalog"
)

readonly MIN_RECORDS=100
readonly MAX_RECORDS=1000

# Размер отправленного тела ответа в байтах
readonly MIN_BODY_BYTES=0
readonly MAX_BODY_BYTES=500000