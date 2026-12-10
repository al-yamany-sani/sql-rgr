class FootballView:
    def show_menu(self):
        print("\n=== РГР: СУБД FOOTBALL COMPETITIONS ===")
        print("1. Переглянути команди (Read)")
        print("2. Додати команду (Create)")
        print("3. Редагувати команду (Update)")
        print("4. Видалити команду (Delete)")
        print("5. Додати гравця (перевірка Foreign Key)")
        print("6. Згенерувати випадкові дані через SQL (generate_series)")
        print("7. Пошук 1: Гравці за шаблоном імені (JOIN + LIKE)")
        print("8. Пошук 2: Матчі команд у діапазоні дат (JOIN + BETWEEN)")
        print("9. Пошук 3: Кількість гравців у командах (JOIN + GROUP BY + HAVING)")
        print("0. Вихід")
        return input("Оберіть пункт меню: ")

    def get_team_input(self):
        team_id = int(input("Введіть Team_ID (число): "))
        name = input("Введіть назву команди: ")
        emblem = input("Введіть посилання на емблему: ")
        return team_id, name, emblem

    def get_player_input(self):
        player_id = int(input("Введіть Player_ID (число): "))
        full_name = input("Введіть ПІБ гравця: ")
        position = input("Введіть позицію (Forward/Midfielder/Defender/Goalkeeper): ")
        team_id = int(input("Введіть Team_ID команди: "))
        return player_id, full_name, position, team_id

    def show_message(self, message):
        print(f"\n[ПОВІДОМЛЕННЯ]: {message}")

    def show_table(self, headers, rows, exec_time=None):
        print("\n" + "=" * 75)
        if exec_time is not None:
            print(f"РЕЗУЛЬТАТИ ЗАПИТУ (Час виконання: {exec_time:.2f} мс)")
        else:
            print("СПИСОК ЗАПИСІВ")
        print("=" * 75)
        print(" | ".join(headers))
        print("-" * 75)
        for row in rows:
            print(" | ".join(str(val) for val in row))
        print("=" * 75)
        print(f"Виведено рядків: {len(rows)}")