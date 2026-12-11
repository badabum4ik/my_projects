import math
import multiprocessing as mp
import random
import sys
import time
from pathlib import Path


PHI = (1 + math.sqrt(5)) / 2 # пропорция золотого сечения
QUEUE = "Очередь"
PASSED = "Сдал"
FAILED = "Провалил"


def read_people(filename):
    """Читает людей из строк вида: Имя Пол"""
    people = []
    with open(filename, encoding="utf-8") as file:
        for line in file:
            if line.strip(): # удаляет пробелы и пустые строки
                name, gender = line.rsplit(maxsplit=1) # строка разделяется справа
                if gender not in ("М", "Ж"):
                    raise ValueError(f"Некорректный пол в строке: {line.strip()}")
                people.append({"name": name, "gender": gender})
    return people


def read_questions(filename):
    """Читает непустые вопросы"""
    with open(filename, encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]


def golden_weights(count, female=False):
    """Создаёт вероятности выбора слов по закону золотого сечения"""
    weights = []
    remainder = 1.0 # остаток
    for _ in range(count - 1):
        weight = remainder / PHI
        weights.append(weight)
        remainder -= weight
    weights.append(remainder)
    return weights[::-1] if female else weights


def choose_word(words, gender):
    """Мальчики чаще выбирают начало, девочки — конец вопроса"""
    weights = golden_weights(len(words), female=gender == "Ж")
    return random.choices(words, weights=weights, k=1)[0]


def examiner_answers(words, gender):
    """Выбирает правильные ответы экзаменатора"""
    remaining = words.copy() # еще не выбранные слова
    answers = set() # множество правильных ответов

    while remaining:
        answer = choose_word(remaining, gender)
        answers.add(answer)
        remaining = [word for word in remaining if word != answer]

        # вероятность выбрать ещё один правильный ответ
        if not remaining or random.random() >= 1 / 3:
            break

    return answers


def take_exam(student, examiner, questions):
    """Задаёт студенту три вопроса и возвращает результат экзамена"""
    correct_count = 0
    correct_questions = set()

    for question_index in random.sample(range(len(questions)), 3):
        words = questions[question_index].split() # разбивает вопрос на слова
        student_answer = choose_word(words, student["gender"])
        correct_answers = examiner_answers(words, examiner["gender"])

        if student_answer in correct_answers:
            correct_count += 1
            correct_questions.add(question_index)

    # плохое настроение: 1/8, хорошее: 1/4, нейтральное: 5/8
    mood = random.random()
    if mood < 1 / 8:
        passed = False
    elif mood < 3 / 8:
        passed = True
    else:
        passed = correct_count > 3 - correct_count

    return passed, correct_questions


def examiner_process(
    examiner_index,
    queue,
    students,
    examiners,
    questions,
    question_scores,
    lock,
    start_time,
    time_scale,
):
    """Работа одного экзаменатора; функция запускается в своём процессе"""
    random.seed() # фиксация состояния - системное время
    examiner = examiners[examiner_index]
    had_lunch = False

    while True:
        elapsed = time.monotonic() - start_time

        # после 30 секунд экзаменатор один раз уходит на обед
        if elapsed >= 30 * time_scale and not had_lunch and len(queue) > 0:
            time.sleep(random.uniform(12, 18) * time_scale)
            had_lunch = True

        # lock гарантирует, что два процесса не возьмут одного студента
        with lock:
            if len(queue) == 0:
                examiner["current"] = "-"
                examiner["finish_time"] = time.monotonic() - start_time
                break

            student_index = queue.pop(0) # берет номер студента и удаляет из начала очереди
            student = students[student_index]
            examiner["current"] = student["name"]

        passed, correct_questions = take_exam(student, examiner, questions)
        exam_duration = random.uniform(
            max(0, len(examiner["name"]) - 1),
            len(examiner["name"]) + 1,
        )
        time.sleep(exam_duration * time_scale)

        with lock:
            student["status"] = PASSED if passed else FAILED
            student["duration"] = exam_duration
            examiner["total"] += 1
            examiner["failed"] += int(not passed)
            examiner["current"] = "-"

            for question_index in correct_questions:
                question_scores[question_index] += 1


def make_table(headers, rows):
    """Строит простую таблицу без сторонних библиотек"""
    rows = [[str(value) for value in row] for row in rows] # все в строки
    widths = [ # макс ширина для каждого столбца
        max([len(headers[index])] + [len(row[index]) for row in rows])
        for index in range(len(headers))
    ]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def make_row(row):
        cells = [
            f" {value.ljust(widths[index])} "
            for index, value in enumerate(row)
        ]
        return "|" + "|".join(cells) + "|"

    lines = [border, make_row(headers), border]
    lines.extend(make_row(row) for row in rows)
    lines.append(border)
    return "\n".join(lines)


def sort_students(students):
    """Сортирует студентов: очередь, сдавшие, провалившие"""
    order = {QUEUE: 0, PASSED: 1, FAILED: 2}
    return sorted(students, key=lambda student: order[student["status"]])


def current_report(students, examiners, elapsed):
    """Формирует промежуточную информацию"""
    student_table = make_table(
        ["Студент", "Статус"],
        [
            [student["name"], student["status"]]
            for student in sort_students(students)
        ],
    )

    examiner_rows = []
    for examiner in examiners:
        work_time = examiner["finish_time"]
        if work_time is None:
            work_time = elapsed
        examiner_rows.append([
            examiner["name"],
            examiner["current"],
            examiner["total"],
            examiner["failed"],
            f"{work_time:.2f}",
        ])

    examiner_table = make_table(
        [
            "Экзаменатор",
            "Текущий студент",
            "Всего студентов",
            "Завалил",
            "Время работы",
        ],
        examiner_rows,
    )
    remaining = sum(student["status"] == QUEUE for student in students)

    return (
        f"{student_table}\n\n{examiner_table}\n\n"
        f"Осталось в очереди: {remaining} из {len(students)}\n"
        f"Время с момента начала экзамена: {elapsed:.2f}"
    )


def names_with_shortest_exam(students):
    """Возвращает имена студентов с минимальной длительностью экзамена"""
    if not students:
        return []
    shortest = min(student["duration"] for student in students)
    return [
        student["name"]
        for student in students
        if math.isclose(student["duration"], shortest)
    ]


def final_report(students, examiners, questions, question_scores, duration):
    """Формирует итоговые таблицы и статистику"""
    students = sort_students(students)
    passed = [student for student in students if student["status"] == PASSED]
    failed = [student for student in students if student["status"] == FAILED]

    student_table = make_table(
        ["Студент", "Статус"],
        [[student["name"], student["status"]] for student in students],
    )
    examiner_table = make_table(
        ["Экзаменатор", "Всего студентов", "Завалил", "Время работы"],
        [
            [
                examiner["name"],
                examiner["total"],
                examiner["failed"],
                f"{examiner['finish_time']:.2f}",
            ]
            for examiner in examiners
        ],
    )

    best_students = names_with_shortest_exam(passed)
    expelled_students = names_with_shortest_exam(failed)

    working_examiners = [examiner for examiner in examiners if examiner["total"]]
    best_examiners = []
    if working_examiners:
        best_rate = min(
            examiner["failed"] / examiner["total"]
            for examiner in working_examiners
        )
        best_examiners = [
            examiner["name"]
            for examiner in working_examiners
            if math.isclose(
                examiner["failed"] / examiner["total"], best_rate
            )
        ]

    best_score = max(question_scores)
    best_questions = [
        question
        for question, score in zip(questions, question_scores)
        if score == best_score
    ]
    exam_succeeded = len(passed) / len(students) > 0.85

    def join_names(items):
        return ", ".join(items) if items else "-"

    return (
        f"{student_table}\n\n{examiner_table}\n\n"
        "Время с момента начала экзамена и до момента его завершения: "
        f"{duration:.2f}\n"
        f"Имена лучших студентов: {join_names(best_students)}\n"
        f"Имена лучших экзаменаторов: {join_names(best_examiners)}\n"
        "Имена студентов, которых после экзамена отчислят: "
        f"{join_names(expelled_students)}\n"
        f"Лучшие вопросы: {join_names(best_questions)}\n"
        f"Вывод: экзамен {'удался' if exam_succeeded else 'не удался'}"
    )


def run_exam(students_data, examiners_data, questions, time_scale=1.0):
    """Создаёт общие данные, запускает процессы и ждёт их завершения"""
    if not students_data:
        raise ValueError("Список студентов пуст")
    if not examiners_data:
        raise ValueError("Список экзаменаторов пуст")
    if len(questions) < 3:
        raise ValueError("В банке должно быть не менее трёх вопросов")

    """Manager создаёт специальные прокси-объекты, изменения которых видны всем процессам"""
    with mp.Manager() as manager:
        queue = manager.list(range(len(students_data)))
        students = manager.list([
            manager.dict({**student, "status": QUEUE, "duration": None})
            for student in students_data
        ])
        examiners = manager.list([
            manager.dict({
                **examiner,
                "current": "-",
                "total": 0,
                "failed": 0,
                "finish_time": None,
            })
            for examiner in examiners_data
        ])
        question_scores = manager.list([0] * len(questions))
        lock = manager.Lock()
        start_time = time.monotonic()

        processes = []
        for index in range(len(examiners)):
            process = mp.Process(
                target=examiner_process,
                args=(
                    index,
                    queue,
                    students,
                    examiners,
                    questions,
                    question_scores,
                    lock,
                    start_time,
                    time_scale,
                ),
            )
            process.start()
            processes.append(process)

        interactive = sys.stdout.isatty() # проверяет, запущена ли программа в интерактивном режиме
        while any(process.is_alive() for process in processes):
            if interactive:
                # главный процесс копирует текущее состояние:
                student_copy = [dict(student) for student in students]
                examiner_copy = [dict(examiner) for examiner in examiners]
                elapsed = time.monotonic() - start_time
                report = current_report(student_copy, examiner_copy, elapsed)
                print(f"\033[2J\033[H{report}", end="", flush=True)
            time.sleep(0.1)

        for process in processes:
            process.join() # дождаться полного завершения процесса
            if process.exitcode != 0:
                raise RuntimeError("Процесс экзаменатора завершился с ошибкой")

        student_copy = [dict(student) for student in students]
        examiner_copy = [dict(examiner) for examiner in examiners]
        scores_copy = list(question_scores)
        duration = max(examiner["finish_time"] for examiner in examiner_copy)

    report = final_report(
        student_copy, examiner_copy, questions, scores_copy, duration
    )
    if interactive:
        print(f"\033[2J\033[H{report}")
    else:
        print(report)


def main():
    """Читает входные файлы и запускает экзамен"""
    folder = Path(__file__).resolve().parent
    try:
        examiners = read_people(folder / "examiners.txt")
        students = read_people(folder / "students.txt")
        questions = read_questions(folder / "questions.txt")
        run_exam(students, examiners, questions)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    mp.freeze_support()
    raise SystemExit(main())
