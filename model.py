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

    # CRUD
    def get_all_teams(self):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('SELECT "Team_ID", "Name", "Emblem" FROM public."Team" ORDER BY "Team_ID" DESC LIMIT 20;')
                    return cur.fetchall(), None
        except psycopg.Error as e:
            return [], f"Помилка БД при отриманні списку команд: {e}"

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

    def add_player(self, player_id, full_name, position, team_id):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        'INSERT INTO public."Player" ("Player_ID", "Full name", "Position", "Team_ID") VALUES (%s, %s, %s, %s);',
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

    # generate_series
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
        except psycopg.Error as e:
            return False, f"Помилка БД під час пакетної генерації даних: {e}"

    # 3 search paramerized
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