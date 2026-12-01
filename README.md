# Online-University-Student-Registration-DBMS
A DBMS made for TMU's CPS510 Database systems course

Students log in to add and drop courses in their own department, and admins log in to manage which courses belong to each course catalog.

Powershell setup
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1


pip install oracledb
pip install python-dotenv
pip install fastapi
pip install uvicorn
pip install pyjwt
pip install argon2-cffi

# OR

pip install -r requirements.txt
```

If you use `requirements.txt`, make sure it also lists `uvicorn`, `pyjwt` and `argon2-cffi`.

Create a `.env` file in the project root with your Oracle credentials and a secret for signing login sessions:

```env
ORACLE_USER=your_oracle_username
ORACLE_PASSWORD=your_oracle_password
ORACLE_DSN=your_oracle_dsn
JWT_SECRET=a_long_random_string

# Optional: seats per section before students go on the waitlist (default 30)
SECTION_CAPACITY=30
```

Generate a value for `JWT_SECRET` with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```


## Run the cmd line app
py cmd_line.py

## Run the application

Start the FastAPI service from the `connection` directory:

```powershell
cd connection
..\venv\Scripts\python.exe -m uvicorn app:app --reload
```

The API runs at `http://localhost:8000`, and its interactive documentation is at `http://localhost:8000/docs`.

Start the TypeScript frontend in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (usually `http://localhost:5173`). The Vite dev server forwards every request starting with `/api` to the FastAPI service at `http://localhost:8000`, so the browser only talks to one address and the login cookie works without any CORS setup. To use a different API address, change the `target` in `frontend/vite.config.ts`.

## Logging in

Log in with the username and password stored in the `Account` table. Whether someone is a student or an admin is decided by which table their account appears in (`Student` or `Admin`).

With the sample data:

| Username | Password | Role | Notes |
|---|---|---|---|
| jsmith | pass1 | Admin | Manages Computer Science, Mathematics and Electrical Engineering |
| slee | pass2 | Admin | Manages Electrical Engineering and Accounting |
| mchen | pass3 | Student | Computer Science |
| edavis | pass4 | Student | Computer Science |
| dbrown | pass5 | Student | Mathematics |
| swilson | pass6 | Student | Computer Science |

Plain-text passwords like the ones above are accepted. The first time an account logs in through the web app, its password in the `Account` table is replaced by a hash (argon2). Any program that compares against the plain-text password will no longer work for accounts that have logged in this way.

To create a new account with a hashed password, run this from the `connection` directory:

```powershell
..\venv\Scripts\python.exe -m scripts.create_user student --id S001 --name "Ada Lovelace" --username ada --password secret123 --department 101 --student-number 50010
..\venv\Scripts\python.exe -m scripts.create_user admin --id A001 --name "Grace Hopper" --username grace --password secret123 --manage-department 101
```

## What each role can do

**Students**
- See their enrolled and waitlisted courses.
- See the sections available in their own department and add or drop them.
- Enrolling is checked against: department, already enrolled or completed, prerequisites, antirequisites, and schedule conflicts with courses already enrolled in the same term.
- A section that has reached its seat limit puts the student on the waitlist instead.

**Admins**
- Browse the course catalogs.
- Add courses to and remove courses from a catalog, but only courses in departments they manage (directly through `DepartmentUsesAdmin`, or through a faculty in `FacultyUsesAdmin`).
- Each change is recorded in `AdminManages` (one row per admin and catalog, holding the latest action).