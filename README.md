# Портфолио: Linux, DevOps, Python и SQL

Практические проекты с исходным кодом, конфигурациями и отчётами.
Для знакомства с DevOps-частью начните с CI/CD, FastCGI в Docker и мониторинга Linux.

## Linux и DevOps

| Проект | Что можно посмотреть | Технологии |
| --- | --- | --- |
| [CI/CD](DO6_CICD_ID_356283-1/README.md) | Сборка, артефакты, стиль, тесты, доставка по SSH и уведомления | GitLab CI, Bash, Python, C, Telegram API |
| [FastCGI в Docker](DO5_SimpleDocker_ID_356282-1/README.md) | Dockerfile, сборка в несколько стадий, nginx и Compose | Docker, Compose, nginx, C |
| [Микросервисы](DO7_Docker_Compose_ID_1219717-1/README.md) | Конфигурация локального стенда и результаты; проект в работе | Compose, Maven, PostgreSQL, RabbitMQ |
| [Мониторинг и нагрузка](DO4_LinuxMonitoring_v2_0_ID_356280-1/README.md) | Генерация данных, анализ логов, отчёты и снимки метрик | Bash, GoAccess, Prometheus, Grafana |
| [Системная информация](DO3_LinuxMonitoring_v1_0_ID_356278-1/README.md) | Консольные утилиты и анализ каталогов | Bash, GNU/Linux |
| [Сеть Linux](DO2/DO2_LinuxNetwork_ID_356275-2/README.md) | Маршрутизация, DHCP, firewall, NAT, SSH-туннели | Ubuntu, VirtualBox, Netplan, iptables |
| [Администрирование Linux](DO1_Linux.ID_356272-1/README.md) | Настройка ОС и диагностика по отчёту | Ubuntu, SSH, cron, системные утилиты |

## Python

| Проект | Содержание |
| --- | --- |
| [Алгоритмы](AP1_Py_T01_ID_1375362-1/README.md) | Числа, матрицы, динамическое программирование и JSON |
| [Конкурентное выполнение](AP1_Py_T02_ID_1375363-1/README.md) | multiprocessing и асинхронный загрузчик |
| [Игровой REST API](AP1_Py_T03_ID_1375365-1/README.md) | Flask, игровая логика и хранение в памяти |
| [API с пользователями](AP1_Py_T04B_ID_1421508-1/README.md) | Авторизация, игра вдвоём, SQLAlchemy и PostgreSQL |

## PostgreSQL

| Проект | Содержание |
| --- | --- |
| [Основные выборки](SQLB1_Basics_ID_574086-1/README.md) | Фильтры, выражения, CASE и подзапросы |
| [Операции с наборами](SQLB2_Retrieving_data_ID_574087-1/README.md) | UNION, INTERSECT, EXCEPT и JOIN |
| [Связи и календарь](SQLB3_Retrieving_data_ID_574089-1/README.md) | Внешние соединения, CTE, даты |
| [Изменение данных](SQLB4_DML_ID_574090-1/README.md) | Аналитика, INSERT, UPDATE, DELETE |
| [Представления](SQLB5_Snapshots_ID_574092-1/README.md) | VIEW и MATERIALIZED VIEW |
| [Индексы](SQLB7_Database_index_ID_574093-1/README.md) | Составные, частичные и функциональные индексы, EXPLAIN |
| [Схема скидок](SQLB8_Integrating_features_ID_574095-1/README.md) | Ограничения, индексы, комментарии и последовательности |

Подготовка общего демонстрационного стенда: [sql-demo](sql-demo/README.md).

## Как читать проекты

README каждого проекта описывает фактическое содержимое и запуск.
Исходники находятся в `src/`, отчёты содержат результаты локальных экспериментов.
Снимки отражают прежнее состояние стендов и не являются результатами непрерывного тестирования.