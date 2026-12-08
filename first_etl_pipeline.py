import logging
import sqlite3

import pandas as pd
import requests
from pydantic import BaseModel, ValidationError

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# JSONPlaceholder - для теста


class User(BaseModel):
    id: int
    name: str
    email: str


def main() -> None:
    url = "https://jsonplaceholder.typicode.com/users"
    try:
        response = requests.get(url, timeout=10)
        # таймаут, чтобы скрипт не висел вечно, если сервер сдох
        response.raise_for_status()
        # если статус 4xx/5xx, выбросит исключение
        data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к API: {e}")
        return
    except ValueError:
        print("Ошибка: API не вернул JSON file")
    pipeline(data)


def pipeline(data: list[dict]) -> None:

    clean_data = []

    for item in data:
        try:
            user = User(**item)
            # превращаем pydantic объект обратно в словарь для pandas
            clean_data.append(user.model_dump())
        except ValidationError:
            logger.warning("Ошибка валидации для: %s", item.get("name"))

    df = pd.json_normalize(clean_data)
    # разворачиваем json в плоскую таблицу

    df_clean = df[["id", "name", "email"]].dropna()
    # оставляем только нужные колонки и убираем NaN

    df_clean = df_clean.rename(
        columns={
            "id": "ID",
            "name": "Имя",
            "email": "Почта",
        }
    )
    # переименовываем их

    conn = sqlite3.connect("company.db")
    df_clean.to_sql("users", conn, if_exists="replace", index=False)
    print(df_clean.head())
    conn.close()
    print("Данные успешно сохранены!")


if __name__ == "__main__":
    main()
