import asyncio # для асинхронной работы
import tempfile # для проверки директории
import threading # для запуска загрузок в отдельном сист. потоке
from contextlib import suppress # для игнора ошибки OSError (при удалении несущ. файла)
from pathlib import Path
from urllib.parse import unquote, urlparse # 1. преобразует закодируемый url, 2. разбивает ссылку на части
from urllib.request import Request, urlopen


DOWNLOAD_TIMEOUT = 15


async def ask_directory():
    """Запрашивает каталог, пока в него нельзя будет записывать файлы"""
    while True:
        # вызывает input() в отдельном потоке
        path = Path(await asyncio.to_thread(input, "Путь для изображений: ")).expanduser()
        try:
            path.mkdir(parents=True, exist_ok=True)
            if not path.is_dir():
                raise NotADirectoryError
            with tempfile.TemporaryFile(dir=path): # проверка на права записи
                pass
            return path
        except (OSError, ValueError):
            print("Некорректный путь или нет доступа. Попробуйте ещё раз.")


def available_path(directory, url, number, reserved):
    """Подбирает безопасное и ещё не занятое имя файла"""
    name = Path(unquote(Path(urlparse(url).path).name)).name.replace("\\", "_") # преобразование url в имя файла
    if name in ("", ".", ".."):
        name = f"image_{number}"

    path = directory / name
    index = 1
    while path.exists() or path.name in reserved: # если файл уже есть или код уже выделил такое имя для другого файла
        path = directory / f"{Path(name).stem}_{index}{Path(name).suffix}" # имя без расширения_индекс.расширение
        index += 1
    reserved.add(path.name)
    return path


def download_sync(url, destination, stopped):
    """Скачивает один файл; функция выполняется в отдельном потоке"""
    temporary = destination.with_name(destination.name + ".part") # временный файл 
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=10) as response, temporary.open("wb") as file: # wb - запись; бинарный режим
            while not stopped.is_set(): # пока нет сигнала остановки
                chunk = response.read(64 * 1024)
                if not chunk:
                    break
                file.write(chunk)
        if stopped.is_set(): # если программа остановилась из-за превышения времени выполнения - загрузка не успешна
            raise TimeoutError
        temporary.replace(destination) # убирает ".part" из названия файла
        return True
    except Exception:
        with suppress(OSError):
            temporary.unlink() # unlink() удаляет файл. Если файла нет, то suppress подавляет ошибку FileNotFoundError
        return False


async def download(url, destination):
    """Запускает загрузку с жёстким общим ограничением времени"""
    loop = asyncio.get_running_loop() # get_running_loop() возвращает текущий активный цикл, который следит за всеми задачами
    result = loop.create_future() # создаёт asyncio.Future, привязанный к loop, когда изменится состояние Future (то есть result) - все кто ждут этого - проснутся
    stopped = threading.Event() # флаг для связи асинхронным кодом и рабочим потоком

    def run():
        success = download_sync(url, destination, stopped)

        def finish():
            if not result.done(): # если Future активен
                result.set_result(success) # True / False

        with suppress(RuntimeError): # подавляет RuntimeError
            loop.call_soon_threadsafe(finish) # при первой возможности выполнит функцию finish в asyncio.run(main())

    threading.Thread(target=run, daemon=True).start() # фоновый поток, выполняет run
    try: # wait_for() ожидает объект result, но не дольше 15 секунд
        return await asyncio.wait_for(result, timeout=DOWNLOAD_TIMEOUT)
    except asyncio.TimeoutError: # исключение
        stopped.set() # установка сигнала остановки для download_sync()
        with suppress(OSError):
            destination.with_name(destination.name + ".part").unlink() # удаление незавершённого файла
        return False


def print_summary(results):
    """Печатает итоговую таблицу"""
    headers = ("Ссылка", "Статус")
    widths = [
        max([len(headers[i])] + [len(row[i]) for row in results])
        for i in range(2)
    ]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def row(values):
        return "|" + "|".join(
            f" {value:<{widths[i]}} " for i, value in enumerate(values)
        ) + "|"

    print("\nСводка об успешных и неуспешных загрузках")
    print(border, row(headers), border, sep="\n")
    for result in results:
        print(row(result))
    print(border)


async def main():
    directory = await ask_directory() # пока ф-ция не отработает - программа не продолжится
    downloads = []
    reserved = set() # множество имен, назначенных текущими загрузками

    while True:
        try: # input в отдельном потоке, без to_thread() прога остановила бы цикл на время ожидания ввода
            url = (await asyncio.to_thread(input, "Ссылка на изображение: ")).strip()
        except EOFError: # если стандартный ввод закончился
            url = ""
        if not url:
            break

        destination = available_path(directory, url, len(downloads) + 1, reserved)
        task = asyncio.create_task(download(url, destination)) # создание асинхронной задачи
        downloads.append((url, task))

    unfinished = sum(not task.done() for _, task in downloads) # task.done() возвращает True или False
    if unfinished:
        print(f"Не все изображения загружены. Ожидаем завершения: {unfinished}")

    # ожидание всех задач
    statuses = await asyncio.gather(*(task for _, task in downloads)) # asyncio.gather() одновременно ожидает все задачи, "*" 
                                                                      # распаковывает генератор задач в отдельные аргументы в порядке переданных задач
    results = [
        (url, "Успех" if success else "Ошибка")
        for (url, _), success in zip(downloads, statuses) # zip объединяет элементы двух списков по одинаковым позициям
    ]
    print_summary(results)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nПрограмма остановлена пользователем.")
