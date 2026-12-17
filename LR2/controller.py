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
                self.handle_teams()
            elif choice == "2":
                self.handle_players()
            elif choice == "3":
                self.handle_matches()
            elif choice == "4":
                self.handle_team_matches()
            elif choice == "5":
                try:
                    count = int(input("Введіть кількість гравців для генерації: "))
                    if count <= 0:
                        self.view.show_message("Кількість має бути більшою за 0.")
                    else:
                        _, msg = self.model.generate_random_data(count)
                        self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Введіть ціле число.")
            elif choice == "6":
                pattern = input("Введіть частину імені гравця: ")
                rows, exec_time, err = self.model.search_players_by_name(pattern)
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Player_ID", "Full_Name", "Position", "Team"], rows, exec_time)
            elif choice == "7":
                s_date = input("Початкова дата (YYYY-MM-DD): ")
                e_date = input("Кінцева дата (YYYY-MM-DD): ")
                rows, exec_time, err = self.model.search_matches_by_date_range(s_date, e_date)
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Match_ID", "Date", "Stadium", "Team"], rows, exec_time)
            elif choice == "8":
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

    def handle_teams(self):
        while True:
            act = self.view.show_crud_menu("Team (Команди)")
            if act == "1":
                rows, err = self.model.get_all_teams()
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Team_ID", "Name", "Emblem"], rows)
            elif act == "2":
                try:
                    t_id, name, emblem = self.view.get_team_input()
                    _, msg = self.model.add_team(t_id, name, emblem)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Team_ID має бути цілим числом.")
            elif act == "3":
                try:
                    t_id, name, emblem = self.view.get_team_input()
                    _, msg = self.model.update_team(t_id, name, emblem)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Team_ID має бути цілим числом.")
            elif act == "4":
                try:
                    t_id = int(input("Введіть Team_ID для видалення: "))
                    _, msg = self.model.delete_team(t_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Team_ID має бути цілим числом.")
            elif act == "0":
                break
            else:
                self.view.show_message("Невірний вибір дії.")

    def handle_players(self):
        while True:
            act = self.view.show_crud_menu("Player (Гравці)")
            if act == "1":
                rows, err = self.model.get_all_players()
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Player_ID", "Full_Name", "Position", "Team_ID"], rows)
            elif act == "2":
                try:
                    p_id, f_name, pos, t_id = self.view.get_player_input()
                    _, msg = self.model.add_player(p_id, f_name, pos, t_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: ID мають бути цілими числами.")
            elif act == "3":
                try:
                    p_id, f_name, pos, t_id = self.view.get_player_input()
                    _, msg = self.model.update_player(p_id, f_name, pos, t_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: ID мають бути цілими числами.")
            elif act == "4":
                try:
                    p_id = int(input("Введіть Player_ID для видалення: "))
                    _, msg = self.model.delete_player(p_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Player_ID має бути цілим числом.")
            elif act == "0":
                break
            else:
                self.view.show_message("Невірний вибір дії.")

    def handle_matches(self):
        while True:
            act = self.view.show_crud_menu("Match (Матчі)")
            if act == "1":
                rows, err = self.model.get_all_matches()
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Match_ID", "Match_Date", "Stadium"], rows)
            elif act == "2":
                try:
                    m_id, m_date, stadium = self.view.get_match_input()
                    _, msg = self.model.add_match(m_id, m_date, stadium)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Match_ID має бути цілим числом.")
            elif act == "3":
                try:
                    m_id, m_date, stadium = self.view.get_match_input()
                    _, msg = self.model.update_match(m_id, m_date, stadium)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Match_ID має бути цілим числом.")
            elif act == "4":
                try:
                    m_id = int(input("Введіть Match_ID для видалення: "))
                    _, msg = self.model.delete_match(m_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: Match_ID має бути цілим числом.")
            elif act == "0":
                break
            else:
                self.view.show_message("Невірний вибір дії.")

    def handle_team_matches(self):
        while True:
            act = self.view.show_crud_menu("Team_Match (Участь у матчах)")
            if act == "1":
                rows, err = self.model.get_all_team_matches()
                if err:
                    self.view.show_message(err)
                else:
                    self.view.show_table(["Team_ID", "Match_ID"], rows)
            elif act == "2":
                try:
                    t_id, m_id = self.view.get_team_match_input()
                    _, msg = self.model.add_team_match(t_id, m_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: ID мають бути цілими числами.")
            elif act == "3":
                try:
                    old_t, old_m = self.view.get_team_match_input("старий ")
                    new_t, new_m = self.view.get_team_match_input("новий ")
                    _, msg = self.model.update_team_match(old_t, old_m, new_t, new_m)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: ID мають бути цілими числами.")
            elif act == "4":
                try:
                    t_id, m_id = self.view.get_team_match_input()
                    _, msg = self.model.delete_team_match(t_id, m_id)
                    self.view.show_message(msg)
                except ValueError:
                    self.view.show_message("Помилка валідації: ID мають бути цілими числами.")
            elif act == "0":
                break
            else:
                self.view.show_message("Невірний вибір дії.")