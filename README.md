# Football Competitions — Database Management Console App (RGR)

Console application built with **Python 3** and **PostgreSQL** (`psycopg3`) using the **Model–View–Controller (MVC)** architectural pattern without an ORM.

## Project Structure

- `main.py` — application entry point.
- `controller.py` — menu navigation and input validation.
- `model.py` — PostgreSQL connection, parameterized CRUD operations, `generate_series` batch data generation, and multi-table search queries with execution timing.
- `view.py` — console menu rendering and formatted table output.
- `config.example.py` — template for database connection credentials.
- `requirements.txt` — Python dependencies.

## Database Schema

The application interacts with a normalized (3NF) PostgreSQL database consisting of four tables:
- `Team (Team_ID PK, Name, Emblem)`
- `Player (Player_ID PK, "Full name", Position, Team_ID FK)`
- `Match (Match_ID PK, Match_Date, Stadium)`
- `Team_Match (Team_ID PK/FK, Match_ID PK/FK)`

## Setup & Installation

1. **Clone the repository:**
   git clone https://github.com/al-yamany-sani/<your-repo-name>.git
   cd <your-repo-name>

2. **Install dependencies:**
   pip install -r requirements.txt

3. **Configure database credentials:**
   Rename `config.example.py` to `config.py` and enter your local PostgreSQL connection settings:
   DB_CONFIG = {
       "dbname": "postgres",
       "user": "postgres",
       "password": "your_password",
       "host": "localhost",
       "port": "5432"
   }

4. **Run the application:**
   python main.py

## Features

- **CRUD Operations:** View, add, update, and delete teams; add players with `FOREIGN KEY` and `PRIMARY KEY` integrity exception handling (`ON DELETE RESTRICT`).
- **Batch Data Generation:** Populates the database with 100,000+ randomized records via PostgreSQL `generate_series()`.
- **Parameterized Search Queries:**
  1. Search players by name pattern (`JOIN` + `LIKE`).
  2. Search team matches within a date range (`JOIN` + `BETWEEN`).
  3. Count players per team with minimum threshold filtering (`JOIN` + `GROUP BY` + `HAVING`).