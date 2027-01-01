# Project Management API

A backend for teams to manage projects and tasks. I built it with FastAPI and MySQL, focusing on who is allowed to do what.

## Features

- Registration and login with hashed passwords and JWT (30-minute tokens)
- Projects: create, view, update, delete
- Project members: add, list, remove
- Tasks: create, assign, set status, priority and due date
- Task list with filters, sorting and pagination
- Database migrations with Alembic
- Automated tests with pytest

## Tech stack

Python, FastAPI, SQLAlchemy, MySQL, Alembic, Pydantic, PyJWT, pytest

## Design decisions

- **Permission checks on the server.** A logged-in user can't open another team's project just by guessing its ID.
- **401 vs 403.** 401 means the user is not logged in; 403 means they are logged in but not allowed.
- **Members in a separate table.** A user can join many projects and a project can have many users, so I used a many-to-many table.
- **Alembic for schema changes.** I can add tables and columns without losing existing data.
- **Removing a member unassigns their tasks**, so they don't keep access through an old assignment.

## What I want to add next

- Task comments
- Running tests automatically with GitHub Actions
- Docker and a live deployment
- Limits on repeated failed logins

## Setup

1. Clone the project.

   ```bash
   git clone https://github.com/venukilli4/project-management.git
   cd project-management
   ```

2. Create a virtual environment and install packages (Windows).

   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Create an empty MySQL database.

4. Create a `.env` file next to `main.py`.

   ```
   DATABASE_URL=mysql+pymysql://USER:PASSWORD@localhost/DB_NAME
   SECRET_KEY=a-long-random-string-of-at-least-32-characters
   ```

5. Create the tables and start the server.

   ```bash
   alembic upgrade head
   uvicorn main:app --reload
   ```

6. Open http://127.0.0.1:8000/docs. Register, log in, then paste the token into **Authorize**.

## Permissions

| Action | Who can do it |
|---|---|
| Update or delete a project, manage members | Project owner, admin |
| View a project and its members | Owner, members, admin |
| Create, edit, delete, assign or prioritise tasks | Project owner, admin |
| View a task and change its status | Owner, assignee, admin |

Tasks can be assigned only to the project owner or a member. New users get the `team_member` role. To make an admin, change the user's `role` to `admin` in the database.

## Tests

```bash
pip install pytest httpx
python -m pytest
```

Tests use a temporary SQLite database, so your MySQL data is not touched.