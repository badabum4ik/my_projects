FROM maven:3.9.13-eclipse-temurin-8-noble AS builder
WORKDIR /app

COPY pom.xml .
# maven скачивает все зависимости, указанные в pom.xml, в локальный maven-кэш образа, без прогресс баров
RUN mvn -B dependency:go-offline

COPY src ./src
# package собирает файл jar из исходного кода без java тестов
RUN mvn -B clean package -DskipTests

FROM eclipse-temurin:17-jre-jammy
WORKDIR /app

COPY --from=builder /app/target/*.jar /app/app.jar

# start.sh предотвращает ошибку подключения к БД, если java запустится раньше PostgreSQL 
COPY start.sh /app/start.sh

RUN chmod +x /app/start.sh

EXPOSE 8084

ENTRYPOINT ["/bin/bash", "/app/start.sh"]
