ANALYZE public."Player";
ANALYZE public."Team";

-- ЗАПИТ 1 (перевірка Hash-індексу: точний пошук =)
EXPLAIN (ANALYZE, BUFFERS)
SELECT p."Player_ID", p."Full name", p."Position", t."Name" AS team_name
FROM public."Player" p
JOIN public."Team" t ON p."Team_ID" = t."Team_ID"
WHERE p."Full name" = 'Andriy Shevchenko';

-- ЗАПИТ 2 (перевірка B-tree: діапазон BETWEEN + сортування ORDER BY)
EXPLAIN (ANALYZE, BUFFERS)
SELECT "Player_ID", "Full name", "Position", "Team_ID"
FROM public."Player"
WHERE "Team_ID" BETWEEN 10 AND 14
ORDER BY "Team_ID" ASC;

-- ЗАПИТ 3 (перевірка B-tree: JOIN + GROUP BY + HAVING)
EXPLAIN (ANALYZE, BUFFERS)
SELECT t."Team_ID", t."Name", COUNT(p."Player_ID") AS player_count
FROM public."Team" t
JOIN public."Player" p ON t."Team_ID" = p."Team_ID"
GROUP BY t."Team_ID", t."Name"
HAVING COUNT(p."Player_ID") >= 950
ORDER BY player_count DESC;

-- ЗАПИТ 4 (перевірка B-tree: фільтр = та групування за позиціями)
EXPLAIN (ANALYZE, BUFFERS)
SELECT "Position", COUNT(*) AS pos_count
FROM public."Player"
WHERE "Team_ID" = 42
GROUP BY "Position"
ORDER BY pos_count DESC;

-- ЗАПИТ 5А (випадок НЕвикористання Hash: LIKE з %)
EXPLAIN (ANALYZE, BUFFERS)
SELECT "Player_ID", "Full name", "Team_ID"
FROM public."Player"
WHERE "Full name" LIKE '%Shevchenko%';

-- ЗАПИТ 5Б (випадок НЕвикористання B-tree: вибірка 25% таблиці)
EXPLAIN (ANALYZE, BUFFERS)
SELECT "Player_ID", "Full name", "Team_ID"
FROM public."Player"
WHERE "Position" = 'Forward';

CREATE INDEX idx_player_team_id_btree ON public."Player" USING btree ("Team_ID");
CREATE INDEX idx_player_fullname_hash ON public."Player" USING hash ("Full name");
CREATE INDEX idx_player_position_btree ON public."Player" USING btree ("Position");

ANALYZE public."Player";
