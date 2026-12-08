import csv
import logging
import sqlite3

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def get_average_salary(employees: list[dict[str, str | int]]) -> float:

    if not employees:
        return 0.0

    total_salary = sum(int(emp["salary"]) for emp in employees)
    # list comprehensions | создало список из зарплат всех сотрудников | sum()
    return total_salary / len(employees)


def filter_by_department(
    employees: list[dict[str, str | int]], department: str
) -> list[dict[str, str | int]]:

    return [emp for emp in employees if emp["department"] == department]
    # генератор списков | берет каждого сотрудника и сравнивает по отделу


def load_employees(filepath: str) -> list[dict[str, str | int]]:
    try:
        with open(filepath, mode="r", encoding="utf-8") as file:
            # открыли файл в моде чтения
            reader = csv.DictReader(file)
            employees = []
            for row in reader:
                # теперь row - словарь | ключи - заголовки
                employee = {
                    "name": row["name"],
                    "department": row["department"],
                    "salary": int(row["salary"]),  # прямо тут в int приводим
                }
                employees.append(employee)

            return employees
    except FileNotFoundError:
        logger.error("файл %s не найден. Возвращаю пустой список.", filepath)
        return []


def save_to_db(employees: list[dict[str, str | int]], db_path: str) -> None:
    query = """
    CREATE TABLE IF NOT EXISTS employees ( 
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        name TEXT NOT NULL,
        salary INTEGER NOT NULL,
        department TEXT NOT NULL
    )
    """
    # создать таблицу если ее не существует
    data_to_insert = [
        (emp["name"], emp["salary"], emp["department"]) for emp in employees
    ]  # создаем список кортежей с данными

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()  # через курсор выполняются запросы

    try:
        cursor.execute(query)  # создали таблицу
        cursor.execute(
            "DELETE FROM employees"
        )  # очищаем таблицу перед новой вставкой (идемпотентность)
        cursor.executemany(
            # вставляем все за раз, цикл может работать минуты - executemany - секунды
            "INSERT INTO employees (name, salary, department) VALUES (?, ?, ?)",
            data_to_insert,
        )
        conn.commit()
    except sqlite3.Error as e:
        logger.error("Ошибка при работе с БД: %s", e)
        conn.rollback()  # пишем в логи ошибку и откатываем изменения
    finally:
        conn.close()  # при любом исходе - закрываем соединение


def read_from_db(db_path: str) -> None:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # выполняем запрос
    cursor.execute("SELECT * FROM employees")
    # забираем все строки
    rows = cursor.fetchall()

    # выводим в консоль
    print("--- Данные из БД ---")
    for row in rows:
        print(row)
        # кортеж вида (1, 'skeet', 500000, 'IT')

    conn.close()  # соединение обязательно закрываем


def main() -> None:
    list_of_employees = load_employees("employees.csv")
    save_to_db(list_of_employees, "company.db")

    avg = get_average_salary(list_of_employees)
    print(f"Средняя зарплата: {avg}")

    filter_employees = filter_by_department(list_of_employees, "IT")
    print(filter_employees)
    read_from_db("company.db")


if __name__ == "__main__":
    main()
