import sqlite3

import pandas as pd

# pandas - стандарт индустрии # БАЗА


# переходим к новому функционалу)
def try_new() -> None:
    df = pd.read_csv("employees.csv")

    print(df.head())
    # по умолчанию выводит первые 5 строк таблицы | df.tail() - 5 последние строк

    print(df["salary"].mean())
    # mean() - среднее арифметическое. .sum(), .max(), .min(), .count() - все работает с коробки

    print(df[df["department"] == "IT"])
    # внутренний [df["department"] == "IT"] - берет колонку и сравнивает ее | создает TRUE/FALSE
    # а внешний df[...] - смотрит на эту маску и оставляет только те строки, где TRUE

    conn = sqlite3.connect("company.db")
    df.to_sql("employees_pandas", conn, if_exists="replace", index=False)
    # записываем датафрейм в таблицу employees_pandas
    # if_exists - та же самая идемпотентность, удаляет старую создает новую
    conn.close()


# try_new()


# святая граиль, group by. агрегация по группам. средняя зп по отделам как пример
def group_by() -> None:
    df = pd.read_csv("employees.csv")

    # экономит БЕСКОНЕЧНОЕ МНОЖЕСТВО ВРЕМЕНИ
    # сгруппируем по колонке отдела
    print(df.groupby("department")["salary"].mean())

    # посчитаем количество сотрудников в каждом отделе
    print(df.groupby("department")["name"].count())

    # Split-Apply-Combine
    # split - разделяет датафрейм на кучу маленьких подтаблиц
    # apply - применяет функцию к каждой подтаблице
    # combine - склеивает обратно в один красивый ответ
    # все это на скорости C | для сравнения скорости: for - 1000 строк, pandas - 1000000


# group_by()


def feature_engine() -> None:
    # трансформация данных | чистим грязные данные
    df = pd.read_csv("employees.csv")

    # создадим новую колонку, допустим - зп после вычета НДФЛ
    df["net_salary"] = df["salary"] * 0.87
    # векторизация. можно умножить всю колонку на число одной строкой. без цикла

    # сортируем данные
    print(df.sort_values(by="salary", ascending=False).head(3))
    # по зп, первые 3, топ 3 то есть

    # NaN - пустые значения. в реальности в csv могут быть пустые ячейки, они же NaN
    # Not a Number
    # df_clean = df.dropna()
    # создали копию датафрейма, удалив в ней все NaN
    # сохраняем в новый csv
    df.to_csv("employees_with_tax.csv", index=False)


feature_engine()
