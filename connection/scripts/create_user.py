"""Create a login (Account + Student or Admin row) with a hashed password.

Run from the project root:

  python -m scripts.create_user student --id S001 --name "Ada Lovelace" \
      --username ada --password secret123 --department 1 --student-number 100001

(The student's DeclaredMajor is set to the department's name; that match is what
puts them in the department.)

  python -m scripts.create_user admin --id A001 --name "Grace Hopper" \
      --username grace --password secret123 --manage-department 1 --manage-department 2
"""
import argparse
from datetime import datetime

import oracledb

from core.OracleConnection import Connection
from core.security import hash_password


def main():
    p = argparse.ArgumentParser()
    p.add_argument("role", choices=["student", "admin"])
    p.add_argument("--id", required=True, help="AccountID (max 10 chars)")
    p.add_argument("--name", required=True)
    p.add_argument("--username", required=True)
    p.add_argument("--password", required=True)
    # student options
    p.add_argument("--department", type=int)
    p.add_argument("--student-number", type=int)
    p.add_argument("--year", type=int, default=1)
    p.add_argument("--dob", default="2005-01-01", help="YYYY-MM-DD")
    # admin options
    p.add_argument("--manage-department", type=int, action="append", default=[])
    a = p.parse_args()

    if a.role == "student" and (a.department is None or a.student_number is None):
        p.error("students need --department and --student-number")

    _, conn = Connection().create_session()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO Account (AccountID, Name, Username, Password) VALUES (:1, :2, :3, :4)",
                [a.id, a.name, a.username, hash_password(a.password)],
            )
            if a.role == "student":
                cur.execute("SELECT Name FROM Department WHERE DepartmentID = :1", [a.department])
                dept = cur.fetchone()
                if not dept:
                    raise SystemExit(f"Department {a.department} does not exist.")
                if len(dept[0]) > 30:
                    raise SystemExit(f"Department name '{dept[0]}' is longer than the 30 characters DeclaredMajor allows.")
                cur.execute(
                    "INSERT INTO Student (AccountID, DeclaredMajor, CurrentAcademicYear, DateOfBirth, "
                    "StudentNumber) VALUES (:1, :2, :3, :4, :5)",
                    [a.id, dept[0], a.year, datetime.strptime(a.dob, "%Y-%m-%d"), a.student_number],
                )
            else:
                cur.execute("INSERT INTO Admin (AccountID) VALUES (:1)", [a.id])
                for dept in a.manage_department:
                    cur.execute(
                        "INSERT INTO DepartmentUsesAdmin (DepartmentID, AccountID) VALUES (:1, :2)",
                        [dept, a.id],
                    )
        conn.commit()
        print(f"Created {a.role} '{a.username}'.")
    except oracledb.Error as error:
        conn.rollback()
        raise SystemExit(f"Failed: {error}")


if __name__ == "__main__":
    main()
