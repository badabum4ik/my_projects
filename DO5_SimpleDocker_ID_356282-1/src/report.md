# Эксперименты с Docker и nginx

Записи о выполненных операциях и наблюдаемых результатах. Сборка собственного FastCGI-сервера описана в [инструкции](README.md).

## Запуск nginx и параметры контейнера

Для опыта использован официальный образ nginx, загруженный командой `docker pull`.
Наличие образа проверено через `docker images`.

![Скачал докер образ](screenshots/image.png)

Контейнер запущен в фоновом режиме через `docker run -d`.
Работающий контейнер отображается в `docker ps`.

![alt text](screenshots/image-1.png)

ключи:  
-d - detached mode, контейнер работает в фоне  
--name - задать имя, вместо случайного

Параметры контейнера получены через `docker inspect`.

![alt text](screenshots/image-2.png)

ключ --size добавляет общий "SizeRootFs" и изменяемый "SizeRw" размеры контейнера

В выводе inspect проверены размеры, публикация портов и адрес контейнера.

Общий размер - 195575808 байт  
Размер изменяемой части - 81920 байт

![alt text](screenshots/image-3.png)

Список замапленных портов пуст:

![alt text](screenshots/image-4.png)
![alt text](screenshots/image-6.png)

"IPAddress": "172.17.0.2"

![alt text](screenshots/image-5.png)

Контейнер остановлен командой `docker stop`.
После остановки проверено его состояние.

Cтатус Exited говорит что контейнер остановлен  
![alt text](screenshots/image-7.png)

Следующий запуск выполнен с публикацией портов 80 и 443 на хосте.

Чтобы не конфликтовать с существующим остановленным контейнером - использую имя nginx-ports

![alt text](screenshots/image-8.png)

Доступность стартовой страницы nginx проверена в браузере на localhost.

![alt text](screenshots/image-9.png)
![alt text](screenshots/image-11.png)

Командой `docker restart` выполнен перезапуск контейнера.
После перезапуска снова проверено состояние контейнера.

![alt text](screenshots/image-10.png)

## Настройка nginx, экспорт и импорт

В этом эксперименте изменена конфигурация nginx и проверен перенос файловой системы контейнера.



Рабочая конфигурация nginx прочитана через `docker exec`.

![alt text](screenshots/image-12.png)

Еще посмотрел default.conf:  
![alt text](screenshots/image-13.png)

Локальная копия nginx.conf получена из контейнера.

Скопировал файл из контейнера на локальную машину запросом  
docker cp nginx-ports:/etc/nginx/nginx.conf ./nginx.conf

В конфигурации включена страница статистики `/status`.

![alt text](screenshots/image-14.png)

Изменённая конфигурация передана обратно через `docker cp`.

![alt text](screenshots/image-15.png)

Перед применением настроек выполнена проверка синтаксиса nginx.

Проверка на корректность и перезапуск внутри контейнера:  
![alt text](screenshots/image-16.png)

Ответ `/status` проверен HTTP-запросом.

![alt text](screenshots/image-17.png)

Файловая система контейнера экспортирована в tar-архив.

![alt text](screenshots/image-18.png)

Перед дальнейшими операциями контейнер остановлен.

![alt text](screenshots/image-19.png)

Проверена попытка удаления образа, на который ещё ссылается контейнер.

Образ не удаляется, так как связан с контейнером  
![alt text](screenshots/image-20.png)

Чтобы разорвать связь с контейнером - выполнить с флагом -f  
![alt text](screenshots/image-21.png)

Затем удалён остановленный контейнер.

![alt text](screenshots/image-22.png)

Из экспортированной файловой системы создан образ через `docker import`.

![alt text](screenshots/image-23.png)

Импортированный образ использован для нового контейнера.

![alt text](screenshots/image-24.png)
nginx -g 'daemon off;' - запрещает nginx уходить в фоновый режим. Если nginx уйдёт в фон, стартовая команда завершится и Docker остановит контейнер

После импорта повторно проверена страница `/status`.

![alt text](screenshots/image-25.png)
