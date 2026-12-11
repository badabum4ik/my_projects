# FastCGI-сервер в Docker

Небольшой сервер на C отвечает через FastCGI, nginx принимает HTTP-запросы.
В репозитории есть обычная сборка и вариант с отдельной стадией компиляции,
непривилегированным пользователем и HEALTHCHECK. Compose добавляет внешний
nginx, который перенаправляет запросы в контейнер приложения.

[Инструкция сборки и запуска](src/README.md) и [отчёт об опытах](src/report.md).
Нужны Docker с Compose; для сборки вне контейнера — компилятор C, libfcgi,
spawn-fcgi и nginx. Бинарник и tar-архивы образов исключены: они пересобираются
из исходников.

Из `src/`:

```bash
docker compose up --build -d
curl http://localhost/
curl http://localhost/status
docker compose down
```
