# pydantic - аналогия struct из Rust
# берет грязный json, прогоняет через строгую схему и говорит либо ok
# либо падает с подробной ошибкой, какое поле не совпало по типу


from pydantic import BaseModel, ValidationError


class User(BaseModel):
    id: int
    name: str
    email: str
    age: int | None = None
    # age тут - необязательно. либо int, либо его нет(None)


def main() -> None:
    raw_data = [
        {"id": 1, "name": "Vlad", "email": "vlad@example.com"},
        {"id": "bad_id", "name": "Skeet", "email": "skeet@example.com"},  # Ошибка!
    ]

    for item in raw_data:
        try:
            user = User(**item)
            # распаковывает словарь | если верно - все данные совпали
            print(f"Валиден: {user.name}, ID: {user.id}")
        except ValidationError as e:
            # неверно - данные не совпали
            print(f"Ошибка валидации для {item.get('name')}:\n{e}")


if __name__ == "__main__":
    main()
