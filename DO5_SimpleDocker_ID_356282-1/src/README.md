## Для part3 

Скомпилировать сервер:  
FCGI_PREFIX="$(brew --prefix fcgi)"

cc server.c \
  -I"$FCGI_PREFIX/include" \
  -L"$FCGI_PREFIX/lib" \
  -lfcgi \
  -o server

запуск сервера через spawn-fcgi:  
spawn-fcgi \
  -a 127.0.0.1 \
  -p 8080 \
  -- ./server

-a — адрес  
-p — порт  
после -- указывается приложение

запуск ngnix:  
nginx -c "$PWD/nginx/nginx.conf"

проверка:  
curl http://localhost:81

остановить nginx:  
nginx -s quit -c "$PWD/nginx/nginx.conf"

поиск PID сервера  
lsof -nP -iTCP:8080 -sTCP:LISTEN


## Для Part 4

Сборка Докера:  
docker build -f Dockerfile.part4 -t simple-server:part4-debian .

Проверки:  
docker images

Первый запуск докера  
docker run -d \
  --name simple-server-part4-debian \
  -p 80:81 \
  simple-server:part4-debian

Вторичный:
docker restart simple-server-part4-debian

Проверки:  
docker ps  
docker exec simple-server-part4-debian nginx -t  
curl http://localhost:80  
curl -i http://localhost:80/status

## Для Part 5

У меня dockle не мог найти образ, поэтому сохранил архивом tar  

➜  src git:(develop) ✗ docker save -o simple-server-part4-debian.tar
docker: 'docker save' requires at least 1 argument

➜  src git:(develop) ✗ docker save -o simple-server-part4-debian.tar simple-server:part4-debian
➜  src git:(develop) ✗ dockle --input simple-server-part4-debian.tar 
WARN    - CIS-DI-0001: Create a user for the container
        * Last user should not be root
INFO    - CIS-DI-0005: Enable Content trust for Docker
        * export DOCKER_CONTENT_TRUST=1 before docker pull/build
INFO    - CIS-DI-0006: Add HEALTHCHECK instruction to the container image
        * not found HEALTHCHECK statement
INFO    - CIS-DI-0008: Confirm safety of setuid/setgid files
        * setuid file: urwxr-xr-x usr/bin/gpasswd
        * setgid file: grwxr-xr-x usr/bin/expiry
        * setuid file: urwxr-xr-x usr/bin/passwd
        * setgid file: grwxr-xr-x usr/sbin/unix_chkpwd
        * setuid file: urwxr-xr-x usr/bin/umount
        * setuid file: urwxr-xr-x usr/bin/newgrp
        * setgid file: grwxr-xr-x usr/bin/chage
        * setuid file: urwxr-xr-x usr/bin/mount
        * setuid file: urwxr-xr-x usr/bin/chsh
        * setuid file: urwxr-xr-x usr/bin/chfn
        * setuid file: urwxr-xr-x usr/bin/su

Запуск  
docker run -d --name simple-server-part5-debian -p 80:81 simple-server:part5-debian  

Проверки  
docker exec simple-server-part5-debian \  
  nginx -t -g 'pid /tmp/nginx.pid;'

curl -i http://localhost:80/
curl -i http://localhost:80/status

## Для Part 6

Браузер
  │ HTTP: http://localhost:80
  ▼
Порт 80 твоего компьютера
  │ Docker: публикация 80:8080
  ▼
Контейнер proxy
  nginx слушает 8080
  │ HTTP: http://app:81
  ▼
Контейнер app — образ из части 5
  nginx слушает 81
  │ FastCGI: 127.0.0.1:8080
  ▼
Сервер на C
  возвращает Hello, World!


docker compose build

docker compose up

docker compose ps