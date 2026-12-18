-- 1. Таблиця журналу аудиту видалених гравців
CREATE TABLE IF NOT EXISTS public."Player_Audit_Log" (
    "Log_ID" SERIAL PRIMARY KEY,
    "Operation" VARCHAR(10) NOT NULL,
    "Player_ID" INTEGER NOT NULL,
    "Full_Name" VARCHAR(150) NOT NULL,
    "Position" VARCHAR(50) NOT NULL,
    "Team_ID" INTEGER NOT NULL,
    "Changed_At" TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Тригерна функція PL/pgSQL (BEFORE INSERT OR DELETE)
CREATE OR REPLACE FUNCTION public.fn_player_before_ins_del()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_target_team_id INTEGER;
    v_total_players  INTEGER := 0;
    v_same_pos_count INTEGER := 0;
    v_gk_count       INTEGER := 0;
    v_max_pos_limit  INTEGER := 0;
    v_rec            RECORD;

    cur_team_players CURSOR (p_team_id INTEGER) FOR
        SELECT "Player_ID", "Position"
        FROM public."Player"
        WHERE "Team_ID" = p_team_id;
BEGIN
    IF TG_OP = 'INSERT' THEN
        NEW."Full name" := btrim(regexp_replace(NEW."Full name", '\s+', ' ', 'g'));
        NEW."Position"  := initcap(btrim(NEW."Position"));
        v_target_team_id := NEW."Team_ID";

        IF NEW."Position" NOT IN ('Forward', 'Midfielder', 'Defender', 'Goalkeeper') THEN
            RAISE EXCEPTION 'Недопустима позиція гравця "%". Дозволено: Forward, Midfielder, Defender, Goalkeeper.', NEW."Position"
                USING ERRCODE = 'P0001';
        END IF;

        OPEN cur_team_players(v_target_team_id);
        LOOP
            FETCH cur_team_players INTO v_rec;
            EXIT WHEN NOT FOUND;

            v_total_players := v_total_players + 1;
            IF v_rec."Position" = NEW."Position" THEN
                v_same_pos_count := v_same_pos_count + 1;
            END IF;
        END LOOP;
        CLOSE cur_team_players;

        IF v_target_team_id >= 1000 THEN
            CASE NEW."Position"
                WHEN 'Goalkeeper' THEN v_max_pos_limit := 2;
                WHEN 'Forward'    THEN v_max_pos_limit := 5;
                WHEN 'Midfielder' THEN v_max_pos_limit := 5;
                WHEN 'Defender'   THEN v_max_pos_limit := 5;
            END CASE;

            IF v_same_pos_count >= v_max_pos_limit THEN
                RAISE EXCEPTION 'Перевищено ліміт заявки команди ID=%: позиція "%" вже має % гравців (максимум %).',
                    v_target_team_id, NEW."Position", v_same_pos_count, v_max_pos_limit
                    USING ERRCODE = 'P0001';
            END IF;
        END IF;

        RETURN NEW;

    ELSIF TG_OP = 'DELETE' THEN
        v_target_team_id := OLD."Team_ID";

        OPEN cur_team_players(v_target_team_id);
        LOOP
            FETCH cur_team_players INTO v_rec;
            EXIT WHEN NOT FOUND;

            v_total_players := v_total_players + 1;
            IF v_rec."Position" = 'Goalkeeper' THEN
                v_gk_count := v_gk_count + 1;
            END IF;
        END LOOP;
        CLOSE cur_team_players;

        IF v_target_team_id >= 1000
           AND OLD."Position" = 'Goalkeeper'
           AND v_gk_count = 1
           AND v_total_players > 1 THEN
            RAISE EXCEPTION 'Заборонено видаляти останнього воротаря (ID=%) із команди ID=%, у якій залишаються % польових гравців.',
                OLD."Player_ID", v_target_team_id, (v_total_players - 1)
                USING ERRCODE = 'P0001';
        END IF;

        INSERT INTO public."Player_Audit_Log" ("Operation", "Player_ID", "Full_Name", "Position", "Team_ID")
        VALUES (TG_OP, OLD."Player_ID", OLD."Full name", OLD."Position", OLD."Team_ID");

        RETURN OLD;
    END IF;

    RETURN NULL;

EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE 'Тригер [trg_player_before_ins_del] перехопив виняток (SQLSTATE=%): %', SQLSTATE, SQLERRM;
        RAISE;
END;
$$;

-- 3. Створення тригера BEFORE INSERT OR DELETE
DROP TRIGGER IF EXISTS trg_player_before_ins_del ON public."Player";

CREATE TRIGGER trg_player_before_ins_del
BEFORE INSERT OR DELETE ON public."Player"
FOR EACH ROW
EXECUTE FUNCTION public.fn_player_before_ins_del();

-- 4. Підготовка тестової команди
INSERT INTO public."Team" ("Team_ID", "Name", "Emblem")
VALUES (1001, 'FC Dynamo Kyiv', 'https://example.com/dynamo.png')
ON CONFLICT ("Team_ID") DO NOTHING;

-- СЦЕНАРІЙ 1 (нормалізація NEW + успішний INSERT)
INSERT INTO public."Player" ("Player_ID", "Full name", "Position", "Team_ID")
VALUES
    (900001, '  Georgiy   Bushchan  ', 'goalkeeper', 1001),
    (900002, '  Ruslan   Neshcheret ', 'goalkeeper', 1001),
    (900003, '  Vladyslav  Vanat    ', 'forward',    1001);

SELECT * FROM public."Player" WHERE "Team_ID" = 1001 ORDER BY "Player_ID";

-- СЦЕНАРІЙ 2 (помилка INSERT: 3-й воротар)
INSERT INTO public."Player" ("Player_ID", "Full name", "Position", "Team_ID")
VALUES (900004, 'Denys Boyko', 'Goalkeeper', 1001);

-- СЦЕНАРІЙ 3 (успішний DELETE + аудит)
DELETE FROM public."Player" WHERE "Player_ID" = 900002;
SELECT * FROM public."Player_Audit_Log";

-- СЦЕНАРІЙ 4 (помилка DELETE: останній воротар)
DELETE FROM public."Player" WHERE "Player_ID" = 900001;
