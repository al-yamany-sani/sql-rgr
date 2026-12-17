import time
import psycopg
from config import DB_CONFIG


class FootballModel:
    def __init__(self):
        self.conn_info = (
            f"dbname={DB_CONFIG['dbname']} user={DB_CONFIG['user']} "
            f"password={DB_CONFIG['password']} host={DB_CONFIG['host']} port={DB_CONFIG['port']}"
        )

    def get_connection(self):
        return psycopg.connect(self.conn_info)

    # ==================== CRUD: TEAM ====================
    def get_all_teams(self):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('SELECT "Team_ID", "Name", "Emblem" FROM public."Team" ORDER BY "Team_ID" DESC LIMIT 20;')
                    return cur.fetchall(), None
        except psycopg.Error:
            return [], "Помилка БД при отриманні списку команд."

    def add_team(self, team_id, name, emblem):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'INSERT INTO public."Team" ("Team_ID", "Name", "Emblem") VALUES (%s, %s, %s);',
                        (team_id, name, emblem)
                    )
                    conn.commit()
            return True, "Команду успішно додано!"
        except psycopg.errors.UniqueViolation:
            return False, f"Помилка цілісності: Команда з ID={team_id} вже існує (порушення PRIMARY KEY)."
        except psycopg.Error:
            return False, "Помилка БД: Не вдалося додати команду. Перевірте коректність даних."

    def update_team(self, team_id, new_name, new_emblem):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'UPDATE public."Team" SET "Name" = %s, "Emblem" = %s WHERE "Team_ID" = %s;',
                        (new_name, new_emblem, team_id)
                    )
                    if cur.rowcount == 0:
                        return False, f"Команду з ID={team_id} не знайдено."
                    conn.commit()
            return True, "Дані команди успішно оновлено!"
        except psycopg.Error:
            return False, "Помилка БД при оновленні даних команди."

    def delete_team(self, team_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('DELETE FROM public."Team" WHERE "Team_ID" = %s;', (team_id,))
                    if cur.rowcount == 0:
                        return False, f"Команду з ID={team_id} не знайдено."
                    conn.commit()
            return True, "Команду успішно видалено!"
        except psycopg.errors.ForeignKeyViolation:
            return False, (
                f"Помилка посилальної цілісності (RESTRICT/NO ACTION): Неможливо видалити команду ID={team_id}, "
                "оскільки до неї прив'язані гравці або матчі."
            )
        except psycopg.Error:
            return False, "Помилка БД при видаленні команди."

    # ==================== CRUD: PLAYER ====================
    def get_all_players(self):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'SELECT "Player_ID", "Full name", "Position", "Team_ID" '
                        'FROM public."Player" ORDER BY "Player_ID" DESC LIMIT 20;'
                    )
                    return cur.fetchall(), None
        except psycopg.Error:
            return [], "Помилка БД при отриманні списку гравців."

    def add_player(self, player_id, full_name, position, team_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'INSERT INTO public."Player" ("Player_ID", "Full name", "Position", "Team_ID") '
                        'VALUES (%s, %s, %s, %s);',
                        (player_id, full_name, position, team_id)
                    )
                    conn.commit()
            return True, "Гравця успішно додано!"
        except psycopg.errors.ForeignKeyViolation:
            return False, f"Помилка цілісності: Команди з Team_ID={team_id} не існує (порушення FOREIGN KEY)."
        except psycopg.errors.UniqueViolation:
            return False, f"Помилка цілісності: Гравець з Player_ID={player_id} вже існує."
        except psycopg.Error:
            return False, "Помилка БД при додаванні гравця."

    def update_player(self, player_id, full_name, position, team_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'UPDATE public."Player" SET "Full name" = %s, "Position" = %s, "Team_ID" = %s '
                        'WHERE "Player_ID" = %s;',
                        (full_name, position, team_id, player_id)
                    )
                    if cur.rowcount == 0:
                        return False, f"Гравця з ID={player_id} не знайдено."
                    conn.commit()
            return True, "Дані гравця успішно оновлено!"
        except psycopg.errors.ForeignKeyViolation:
            return False, f"Помилка цілісності: Команди з Team_ID={team_id} не існує (порушення FOREIGN KEY)."
        except psycopg.Error:
            return False, "Помилка БД при оновленні даних гравця."

    def delete_player(self, player_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('DELETE FROM public."Player" WHERE "Player_ID" = %s;', (player_id,))
                    if cur.rowcount == 0:
                        return False, f"Гравця з ID={player_id} не знайдено."
                    conn.commit()
            return True, "Гравця успішно видалено!"
        except psycopg.Error:
            return False, "Помилка БД при видаленні гравця."

    # ==================== CRUD: MATCH ====================
    def get_all_matches(self):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'SELECT "Match_ID", "Match_Date", "Stadium" '
                        'FROM public."Match" ORDER BY "Match_ID" DESC LIMIT 20;'
                    )
                    return cur.fetchall(), None
        except psycopg.Error:
            return [], "Помилка БД при отриманні списку матчів."

    def add_match(self, match_id, match_date, stadium):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'INSERT INTO public."Match" ("Match_ID", "Match_Date", "Stadium") VALUES (%s, %s, %s);',
                        (match_id, match_date, stadium)
                    )
                    conn.commit()
            return True, "Матч успішно додано!"
        except psycopg.errors.UniqueViolation:
            return False, f"Помилка цілісності: Матч з ID={match_id} вже існує (порушення PRIMARY KEY)."
        except psycopg.Error:
            return False, "Помилка БД при додаванні матчу (перевірте формат дати YYYY-MM-DD)."

    def update_match(self, match_id, match_date, stadium):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'UPDATE public."Match" SET "Match_Date" = %s, "Stadium" = %s WHERE "Match_ID" = %s;',
                        (match_date, stadium, match_id)
                    )
                    if cur.rowcount == 0:
                        return False, f"Матч з ID={match_id} не знайдено."
                    conn.commit()
            return True, "Дані матчу успішно оновлено!"
        except psycopg.Error:
            return False, "Помилка БД при оновленні матчу (перевірте формат дати YYYY-MM-DD)."

    def delete_match(self, match_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('DELETE FROM public."Match" WHERE "Match_ID" = %s;', (match_id,))
                    if cur.rowcount == 0:
                        return False, f"Матч з ID={match_id} не знайдено."
                    conn.commit()
            return True, "Матч успішно видалено!"
        except psycopg.errors.ForeignKeyViolation:
            return False, (
                f"Помилка посилальної цілісності (RESTRICT/NO ACTION): Неможливо видалити матч ID={match_id}, "
                "оскільки до нього прив'язані команди у таблиці Team_Match."
            )
        except psycopg.Error:
            return False, "Помилка БД при видаленні матчу."

    # ==================== CRUD: TEAM_MATCH ====================
    def get_all_team_matches(self):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'SELECT "Team_ID", "Match_ID" FROM public."Team_Match" '
                        'ORDER BY "Match_ID" DESC, "Team_ID" ASC LIMIT 20;'
                    )
                    return cur.fetchall(), None
        except psycopg.Error:
            return [], "Помилка БД при отриманні списку участі команд у матчах."

    def add_team_match(self, team_id, match_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'INSERT INTO public."Team_Match" ("Team_ID", "Match_ID") VALUES (%s, %s);',
                        (team_id, match_id)
                    )
                    conn.commit()
            return True, "Команду успішно прив'язано до матчу!"
        except psycopg.errors.ForeignKeyViolation:
            return False, "Помилка цілісності: Вказаний Team_ID або Match_ID не існує (порушення FOREIGN KEY)."
        except psycopg.errors.UniqueViolation:
            return False, "Помилка цілісності: Ця команда вже зареєстрована на цей матч (порушення PRIMARY KEY)."
        except psycopg.Error:
            return False, "Помилка БД при додаванні запису в Team_Match."

    def update_team_match(self, old_team_id, old_match_id, new_team_id, new_match_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'UPDATE public."Team_Match" SET "Team_ID" = %s, "Match_ID" = %s '
                        'WHERE "Team_ID" = %s AND "Match_ID" = %s;',
                        (new_team_id, new_match_id, old_team_id, old_match_id)
                    )
                    if cur.rowcount == 0:
                        return False, "Запис із вказаними старими Team_ID та Match_ID не знайдено."
                    conn.commit()
            return True, "Запис участі в матчі успішно оновлено!"
        except psycopg.errors.ForeignKeyViolation:
            return False, "Помилка цілісності: Новий Team_ID або Match_ID не існує (порушення FOREIGN KEY)."
        except psycopg.errors.UniqueViolation:
            return False, "Помилка цілісності: Така пара Team_ID та Match_ID вже існує."
        except psycopg.Error:
            return False, "Помилка БД при оновленні запису в Team_Match."

    def delete_team_match(self, team_id, match_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'DELETE FROM public."Team_Match" WHERE "Team_ID" = %s AND "Match_ID" = %s;',
                        (team_id, match_id)
                    )
                    if cur.rowcount == 0:
                        return False, "Запис із вказаними Team_ID та Match_ID не знайдено."
                    conn.commit()
            return True, "Запис участі в матчі успішно видалено!"
        except psycopg.Error:
            return False, "Помилка БД при видаленні запису з Team_Match."

    # ==================== GENERATE SERIES ====================
    def generate_random_data(self, players_count):
        start_time = time.time()
        sql_teams = '''
            INSERT INTO public."Team" ("Team_ID", "Name", "Emblem")
            SELECT g, 'Team_' || g, 'https://example.com/logo_' || g || '.png'
            FROM generate_series(1, 100) AS g
            ON CONFLICT ("Team_ID") DO NOTHING;
        '''
        sql_matches = '''
            INSERT INTO public."Match" ("Match_ID", "Match_Date", "Stadium")
            SELECT 
                g,
                CURRENT_DATE - (random() * 365)::integer,
                (ARRAY['Wembley', 'Old Trafford', 'Camp Nou', 'San Siro', 'Allianz Arena'])[floor(random() * 5 + 1)]
            FROM generate_series(1, 500) AS g
            ON CONFLICT ("Match_ID") DO NOTHING;
        '''
        sql_players = '''
            INSERT INTO public."Player" ("Player_ID", "Full name", "Position", "Team_ID")
            SELECT 
                g,
                (ARRAY['Alex', 'John', 'Carlos', 'David', 'Marco', 'Leo', 'Cristiano', 'Andriy'])[floor(random() * 8 + 1)] || ' ' ||
                (ARRAY['Smith', 'Silva', 'Johnson', 'Shevchenko', 'Mueller', 'Rossi', 'Gomez'])[floor(random() * 7 + 1)],
                (ARRAY['Forward', 'Midfielder', 'Defender', 'Goalkeeper'])[floor(random() * 4 + 1)],
                floor(random() * 100 + 1)::integer
            FROM generate_series(1, %s) AS g
            ON CONFLICT ("Player_ID") DO NOTHING;
        '''
        sql_team_match = '''
            INSERT INTO public."Team_Match" ("Team_ID", "Match_ID")
            SELECT t.g_team, m.g_match
            FROM generate_series(1, 100) AS t(g_team)
            CROSS JOIN generate_series(1, 50) AS m(g_match)
            WHERE NOT EXISTS (
                SELECT 1 FROM public."Team_Match" tm
                WHERE tm."Team_ID" = t.g_team AND tm."Match_ID" = m.g_match
            );
        '''
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(sql_teams)
                    cur.execute(sql_matches)
                    cur.execute(sql_players, (players_count,))
                    cur.execute(sql_team_match)
                    conn.commit()
            exec_time = (time.time() - start_time) * 1000
            return True, f"Дані згенеровано SQL-запитами (гравців до {players_count}) за {exec_time:.2f} мс!"
        except psycopg.Error:
            return False, "Помилка БД під час пакетної генерації даних."

    # ==================== 3 SEARCH QUERIES ====================
    def search_players_by_name(self, pattern):
        start_time = time.time()
        query = '''
            SELECT p."Player_ID", p."Full name", p."Position", t."Name" AS "Team_Name"
            FROM public."Player" p
            JOIN public."Team" t ON p."Team_ID" = t."Team_ID"
            WHERE p."Full name" LIKE %s
            LIMIT 25;
        '''
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (f"%{pattern}%",))
                    rows = cur.fetchall()
            exec_time = (time.time() - start_time) * 1000
            return rows, exec_time, None
        except psycopg.Error:
            return [], 0, "Помилка виконання пошуку гравців."

    def search_matches_by_date_range(self, start_date, end_date):
        start_time = time.time()
        query = '''
            SELECT m."Match_ID", m."Match_Date", m."Stadium", t."Name"
            FROM public."Match" m
            JOIN public."Team_Match" mt ON m."Match_ID" = mt."Match_ID"
            JOIN public."Team" t ON mt."Team_ID" = t."Team_ID"
            WHERE m."Match_Date" BETWEEN %s AND %s
            ORDER BY m."Match_Date" ASC
            LIMIT 25;
        '''
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (start_date, end_date))
                    rows = cur.fetchall()
            exec_time = (time.time() - start_time) * 1000
            return rows, exec_time, None
        except psycopg.Error:
            return [], 0, "Помилка виконання пошуку матчів (перевірте формат дати YYYY-MM-DD)."

    def get_team_player_counts(self, min_players):
        start_time = time.time()
        query = '''
            SELECT t."Team_ID", t."Name", COUNT(p."Player_ID") AS player_count
            FROM public."Team" t
            JOIN public."Player" p ON t."Team_ID" = p."Team_ID"
            GROUP BY t."Team_ID", t."Name"
            HAVING COUNT(p."Player_ID") >= %s
            ORDER BY player_count DESC
            LIMIT 25;
        '''
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (min_players,))
                    rows = cur.fetchall()
            exec_time = (time.time() - start_time) * 1000
            return rows, exec_time, None
        except psycopg.Error:
            return [], 0, "Помилка виконання агрегованого запиту."