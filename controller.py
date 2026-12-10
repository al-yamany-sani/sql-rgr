from model import FootballModel
from view import FootballView


class FootballController:
    def __init__(self):
        self.model = FootballModel()
        self.view = FootballView()

    def run(self):
        while True:
            choice = self.view.show_menu()

            if choice == "1":
                rows, err = self.model.get_all_teams()
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Team_ID", "Name", "Emblem"], rows)

            elif choice == "2":
                try:
                    t_id, name, emblem = self.view.get_team_input()
                    _, msg = self.model.add_team(t_id, name, emblem)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Team_ID має бути цілим числом.")

            elif choice == "3":
                try:
                    t_id, name, emblem = self.view.get_team_input()
                    _, msg = self.model.update_team(t_id, name, emblem)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Team_ID має бути цілим числом.")

            elif choice == "4":
                try:
                    t_id = int(input("Введіть Team_ID для видалення: "))
                    _, msg = self.model.delete_team(t_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Team_ID має бути цілим числом.")

            elif choice == "5":
                try:
                    p_id, f_name, pos, t_id = self.view.get_player_input()
                    _, msg = self.model.add_player(p_id, f_name, pos, t_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: ID мають бути цілими числами.")

            elif choice == "6":
                try:
                    count = int(input("Введіть кількість гравців для генерації: "))
                    if count <= 0:
                        self.view.show_message("Кількість має бути більшою за 0.")
                    else:
                        _, msg = self.model.generate_random_data(count)
                        self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Введіть ціле число.")

            elif choice == "7":
                pattern = input("Введіть частину імені гравця: ")
                rows, exec_time, err = self.model.search_players_by_name(pattern)
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Player_ID", "Full_Name", "Position", "Team"], rows, exec_time)

            elif choice == "8":
                s_date = input("Початкова дата (YYYY-MM-DD): ")
                e_date = input("Кінцева дата (YYYY-MM-DD): ")
                rows, exec_time, err = self.model.search_matches_by_date_range(s_date, e_date)
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Match_ID", "Date", "Stadium", "Team"], rows, exec_time)

            elif choice == "9":
                try:
                    min_p = int(input("Мінімальна кількість гравців у команді (HAVING): "))
                    rows, exec_time, err = self.model.get_team_player_counts(min_p)
                    if err:
                        self.view.show_message(err)
                    else:
                        self.view.show_table(["Team_ID", "Team_Name", "Players_Count"], rows, exec_time)
                except ValueError:
                    self.view.show_message("Помилка валідації: Введіть число.")

            elif choice == "0":
                print("Роботу завершено.")
                break
            else:
                self.view.show_message("Невірний пункт меню.")