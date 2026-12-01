import os
from core.OracleConnection import Connection
from core.security import (
    COOKIE_NAME, TOKEN_HOURS, check_password, create_token, current_user,
    require_admin, require_student,
)
from schemas.course_schema import CourseCreate
from schemas.auth_schema import LoginIn
from schemas.enrollment_schema import EnrollIn, CatalogCourseIn
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
import oracledb

connection = Connection()
cursor, conn = connection.create_session()

# The shared cursor isn't thread-safe, so every endpoint is `async def`: FastAPI then
# runs them one at a time on the event loop instead of in parallel worker threads.

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health/db")
async def check_database():
    try:
        cursor.execute("SELECT 1 FROM DUAL")
        return {"database": "connected"}
    except oracledb.Error as error:
        raise HTTPException(status_code=503, detail="Oracle Database query failed.") from error

@app.get("/courses")
async def get_courses():
    cursor.execute("SELECT CourseID, CourseName FROM COURSE")
    return [{"id": row[0], "name": row[1]} for row in cursor.fetchall()]

@app.post("/courses")
async def create_course(crs: CourseCreate):
    try:
        cursor.execute(
            "INSERT INTO COURSE VALUES (:1, :2, :3, :4)",
            [crs.id, crs.name, crs.creditHours, crs.department_id]
        )
        conn.commit()
        return {"message": "Course added"}
    except oracledb.IntegrityError:
        # Catches ORA-02291 if the frontend sends a department_id that doesn't exist
        raise HTTPException(status_code=400, detail="Invalid department_id: Department does not exist.")


# ---------- login ----------

@app.post("/auth/login")
async def login(body: LoginIn, response: Response):
    cursor.execute(
        """
        SELECT a.AccountID, a.Name, a.Password,
               CASE WHEN ad.AccountID IS NOT NULL THEN 'admin'
                    WHEN s.AccountID  IS NOT NULL THEN 'student'
               END
          FROM Account a
          LEFT JOIN Admin   ad ON ad.AccountID = a.AccountID
          LEFT JOIN Student s  ON s.AccountID  = a.AccountID
         WHERE a.Username = :username
        """,
        username=body.username,
    )
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    ok, new_hash = check_password(row[2], body.password)
    if not ok:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    if row[3] is None:
        raise HTTPException(status_code=403, detail="This account is neither a student nor an admin")
    if new_hash:
        # The stored password was plain text: now that it's verified, save a hash instead
        cursor.execute("UPDATE Account SET Password = :p WHERE AccountID = :a", p=new_hash, a=row[0])
        conn.commit()

    response.set_cookie(
        COOKIE_NAME, create_token(row[0], row[3]),
        httponly=True, samesite="lax", max_age=TOKEN_HOURS * 3600,
        secure=False,  # set True once you serve over HTTPS
    )
    return {"id": row[0], "name": row[1], "role": row[3]}

@app.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie(COOKIE_NAME)
    return {"message": "Logged out"}

@app.get("/auth/me")
async def me(user: dict = Depends(current_user)):
    cursor.execute("SELECT Name FROM Account WHERE AccountID = :a", a=user["sub"])
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=401, detail="Account no longer exists")
    return {"id": user["sub"], "name": row[0], "role": user["role"]}


# ---------- student: view, add and drop courses ----------

NOT_PASSED = "('F', 'W', 'I', 'NC')"  # grades that don't count as having completed a course

# The Section table has no capacity column, so every section uses this seat limit.
# Override it with SECTION_CAPACITY in your .env.
SECTION_CAPACITY = int(os.getenv("SECTION_CAPACITY", "30"))

def count(sql, **binds):
    cursor.execute(sql, **binds)
    return cursor.fetchone()[0]

def get_student(account_id):
    cursor.execute(
        """
        SELECT StudentNumber
          FROM Student
         WHERE AccountID = :a
        """,
        a=account_id,
    )
    row = cursor.fetchone()

    if not row:
        raise HTTPException(
            status_code=403,
            detail="No student record for this account"
        )

    return row[0]  # StudentNumber

@app.get("/me/enrollments")
async def my_enrollments(user: dict = Depends(require_student)):
    student_number = get_student(user["sub"])
    cursor.execute(
        """
        SELECT e.CourseID, c.CourseName, e.SectionNumber, s.Year, s.Semester, 'enrolled'
          FROM EnrollInto e
          JOIN Course  c ON c.CourseID = e.CourseID
          JOIN Section s ON s.CourseID = e.CourseID AND s.SectionNumber = e.SectionNumber
         WHERE e.StudentNumber = :sn
        UNION ALL
        SELECT w.CourseID, c.CourseName, w.SectionNumber, s.Year, s.Semester, 'waitlisted'
          FROM WaitListInto w
          JOIN Course  c ON c.CourseID = w.CourseID
          JOIN Section s ON s.CourseID = w.CourseID AND s.SectionNumber = w.SectionNumber
         WHERE w.StudentNumber = :sn
        ORDER BY 1, 3
        """,
        sn=student_number,
    )
    return [
        {"courseId": r[0], "courseName": r[1], "sectionNumber": r[2],
         "year": r[3], "semester": r[4], "status": r[5]}
        for r in cursor.fetchall()
    ]

@app.get("/me/available-sections")
async def available_sections(user: dict = Depends(require_student)):
    student_number = get_student(user["sub"])

    cursor.execute(
        """
        SELECT s.CourseID, c.CourseName, s.SectionNumber, s.Year, s.Semester,
               (SELECT COUNT(*) FROM EnrollInto e
                 WHERE e.CourseID = s.CourseID
                   AND e.SectionNumber = s.SectionNumber)
          FROM Section s
          JOIN Course c ON c.CourseID = s.CourseID
         WHERE NOT EXISTS (
                   SELECT 1 FROM EnrollInto e
                    WHERE e.StudentNumber = :sn
                      AND e.CourseID = s.CourseID
               )
           AND NOT EXISTS (
                   SELECT 1 FROM WaitListInto w
                    WHERE w.StudentNumber = :sn
                      AND w.CourseID = s.CourseID
               )
         ORDER BY s.CourseID, s.SectionNumber
        """,
        sn=student_number,
    )

    return [
        {
            "courseId": r[0],
            "courseName": r[1],
            "sectionNumber": r[2],
            "year": r[3],
            "semester": r[4],
            "capacity": SECTION_CAPACITY,
            "enrolledCount": r[5]
        }
        for r in cursor.fetchall()
    ]

@app.post("/enrollments", status_code=201)
async def enroll(body: EnrollIn, user: dict = Depends(require_student)):
    account_id = user["sub"]
    student_number = get_student(account_id)

    # Verify that the section exists, regardless of department
    cursor.execute(
        """
        SELECT 1
        FROM Section
        WHERE CourseID = :cid
        AND SectionNumber = :sec
        """,
        cid=body.courseId,
        sec=body.sectionNumber,
    )

    if not cursor.fetchone():
        raise HTTPException(
            status_code=404,
            detail="That section does not exist"
        )
    capacity = SECTION_CAPACITY

    # Not already enrolled, waitlisted, or finished with this course
    if count("SELECT COUNT(*) FROM EnrollInto WHERE StudentNumber = :sn AND CourseID = :cid",
             sn=student_number, cid=body.courseId) or \
       count("SELECT COUNT(*) FROM WaitListInto WHERE StudentNumber = :sn AND CourseID = :cid",
             sn=student_number, cid=body.courseId):
        raise HTTPException(status_code=409, detail="You are already enrolled or waitlisted in this course")
    if count(f"SELECT COUNT(*) FROM Transcript WHERE AccountID = :a AND CourseID = :cid "
             f"AND Grade IS NOT NULL AND Grade NOT IN {NOT_PASSED}",
             a=account_id, cid=body.courseId):
        raise HTTPException(status_code=409, detail="You have already completed this course")

    # Prerequisites
    cursor.execute(
        f"""
        SELECT p.PrerequisiteID FROM Prerequisite p
         WHERE p.CourseID = :cid
           AND NOT EXISTS (SELECT 1 FROM Transcript t
                            WHERE t.AccountID = :a AND t.CourseID = p.PrerequisiteID
                              AND t.Grade IS NOT NULL AND t.Grade NOT IN {NOT_PASSED})
        """,
        cid=body.courseId, a=account_id,
    )
    missing = [r[0] for r in cursor.fetchall()]
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing prerequisite(s): {', '.join(missing)}")

    # Antirequisites (either direction) already completed or currently enrolled
    cursor.execute(
        f"""
        SELECT x.other FROM (
            SELECT AntirequisiteID AS other FROM Antirequisite WHERE CourseID = :cid
            UNION
            SELECT CourseID AS other FROM Antirequisite WHERE AntirequisiteID = :cid
        ) x
         WHERE x.other IN (SELECT CourseID FROM Transcript
                            WHERE AccountID = :a AND Grade IS NOT NULL AND Grade NOT IN {NOT_PASSED})
            OR x.other IN (SELECT CourseID FROM EnrollInto WHERE StudentNumber = :sn)
        """,
        cid=body.courseId, a=account_id, sn=student_number,
    )
    clashes = [r[0] for r in cursor.fetchall()]
    if clashes:
        raise HTTPException(status_code=400, detail=f"Not allowed together with: {', '.join(clashes)}")

    # Time conflict with a section they're already enrolled in, same term
    if count(
        """
        SELECT COUNT(*)
          FROM Schedule ns
          JOIN Section  nsec ON nsec.CourseID = ns.CourseID AND nsec.SectionNumber = ns.SectionNumber
          JOIN EnrollInto e  ON e.StudentNumber = :sn
          JOIN Section  esec ON esec.CourseID = e.CourseID AND esec.SectionNumber = e.SectionNumber
                            AND esec.Year = nsec.Year AND esec.Semester = nsec.Semester
          JOIN Schedule es   ON es.CourseID = e.CourseID AND es.SectionNumber = e.SectionNumber
         WHERE ns.CourseID = :cid AND ns.SectionNumber = :sec
           AND ns.DayName = es.DayName
           AND ns.StartTime < es.EndTime AND ns.EndTime > es.StartTime
        """,
        sn=student_number, cid=body.courseId, sec=body.sectionNumber,
    ):
        raise HTTPException(status_code=409, detail="This section's schedule conflicts with a course you are already enrolled in")

    # A full section sends the student to the waitlist instead
    enrolled = count("SELECT COUNT(*) FROM EnrollInto WHERE CourseID = :cid AND SectionNumber = :sec",
                     cid=body.courseId, sec=body.sectionNumber)
    table, status, message = "EnrollInto", "enrolled", "Enrolled"
    if enrolled >= capacity:
        table, status, message = "WaitListInto", "waitlisted", "Section is full: you were added to the waitlist"

    try:
        cursor.execute(
            f"INSERT INTO {table} (StudentNumber, CourseID, SectionNumber) VALUES (:sn, :cid, :sec)",
            sn=student_number, cid=body.courseId, sec=body.sectionNumber,
        )
        conn.commit()
        return {"message": message, "status": status}
    except oracledb.IntegrityError:
        conn.rollback()
        raise HTTPException(status_code=409, detail="Could not enrol: already registered or section missing")

@app.delete("/enrollments/{course_id}/{section_number}")
async def drop_course(course_id: str, section_number: int, user: dict = Depends(require_student)):
    student_number = get_student(user["sub"])
    removed = 0
    for table in ("EnrollInto", "WaitListInto"):
        cursor.execute(
            f"DELETE FROM {table} WHERE StudentNumber = :sn AND CourseID = :cid AND SectionNumber = :sec",
            sn=student_number, cid=course_id, sec=section_number,
        )
        removed += cursor.rowcount
    if removed == 0:
        conn.rollback()
        raise HTTPException(status_code=404, detail="You are not enrolled in that section")
    conn.commit()
    return {"message": "Removed"}


# ---------- admin: manage which courses are in a catalog ----------

# Departments an admin may manage: assigned directly, or any department of an assigned faculty
ADMIN_DEPARTMENTS = """
    SELECT DepartmentID FROM DepartmentUsesAdmin WHERE AccountID = :acct
    UNION
    SELECT d.DepartmentID FROM Department d
      JOIN FacultyUsesAdmin f ON f.FacultyID = d.FacultyID
     WHERE f.AccountID = :acct
"""

def check_catalog(catalog_id):
    cursor.execute("SELECT 1 FROM CourseCatalog WHERE CatalogID = :c", c=catalog_id)
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Catalog not found")

def check_admin_manages(account_id, course_id):
    cursor.execute("SELECT 1 FROM Course WHERE CourseID = :cid", cid=course_id)
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Course not found")
    if not count(
        f"SELECT COUNT(*) FROM Course WHERE CourseID = :cid AND DepartmentID IN ({ADMIN_DEPARTMENTS})",
        cid=course_id, acct=account_id,
    ):
        raise HTTPException(status_code=403, detail="You don't manage this course's department")

def log_admin_action(account_id, catalog_id, action):
    # AdminManages holds one row per (admin, catalog), so this keeps the latest action
    cursor.execute(
        """
        MERGE INTO AdminManages t
        USING (SELECT :acct AS AccountID, :cat AS CatalogID FROM DUAL) s
           ON (t.AccountID = s.AccountID AND t.CatalogID = s.CatalogID)
         WHEN MATCHED THEN UPDATE SET t.ActionType = :act, t.TimeStamp = SYSTIMESTAMP
         WHEN NOT MATCHED THEN INSERT (AccountID, CatalogID, ActionType, TimeStamp)
              VALUES (s.AccountID, s.CatalogID, :act, SYSTIMESTAMP)
        """,
        acct=account_id, cat=catalog_id, act=action,
    )

@app.get("/catalogs")
async def get_catalogs(_: dict = Depends(current_user)):
    cursor.execute("SELECT CatalogID, CatalogName FROM CourseCatalog ORDER BY CatalogName")
    return [{"id": r[0], "name": r[1]} for r in cursor.fetchall()]

@app.get("/catalogs/{catalog_id}/courses")
async def get_catalog_courses(catalog_id: int, _: dict = Depends(current_user)):
    check_catalog(catalog_id)
    cursor.execute(
        """
        SELECT c.CourseID, c.CourseName, c.CreditHours, d.Name
          FROM CourseEntry ce
          JOIN Course     c ON c.CourseID = ce.CourseID
          JOIN Department d ON d.DepartmentID = c.DepartmentID
         WHERE ce.CatalogID = :cat
         ORDER BY c.CourseID
        """,
        cat=catalog_id,
    )
    return [{"courseId": r[0], "courseName": r[1], "creditHours": float(r[2]), "department": r[3]}
            for r in cursor.fetchall()]

@app.get("/catalogs/{catalog_id}/addable-courses")
async def get_addable_courses(catalog_id: int, admin: dict = Depends(require_admin)):
    # Courses in departments this admin manages that aren't in the catalog yet
    check_catalog(catalog_id)
    cursor.execute(
        f"""
        SELECT c.CourseID, c.CourseName, c.CreditHours, d.Name
          FROM Course c
          JOIN Department d ON d.DepartmentID = c.DepartmentID
         WHERE c.DepartmentID IN ({ADMIN_DEPARTMENTS})
           AND NOT EXISTS (SELECT 1 FROM CourseEntry ce
                            WHERE ce.CatalogID = :cat AND ce.CourseID = c.CourseID)
         ORDER BY c.CourseID
        """,
        acct=admin["sub"], cat=catalog_id,
    )
    return [{"courseId": r[0], "courseName": r[1], "creditHours": float(r[2]), "department": r[3]}
            for r in cursor.fetchall()]

@app.post("/catalogs/{catalog_id}/courses", status_code=201)
async def add_course_to_catalog(catalog_id: int, body: CatalogCourseIn, admin: dict = Depends(require_admin)):
    check_catalog(catalog_id)
    check_admin_manages(admin["sub"], body.courseId)
    try:
        cursor.execute(
            "INSERT INTO CourseEntry (CatalogID, CourseID) VALUES (:cat, :cid)",
            cat=catalog_id, cid=body.courseId,
        )
    except oracledb.IntegrityError:
        conn.rollback()
        raise HTTPException(status_code=409, detail="That course is already in this catalog")
    log_admin_action(admin["sub"], catalog_id, f"ADD {body.courseId}")
    conn.commit()
    return {"message": "Course added to catalog"}

@app.delete("/catalogs/{catalog_id}/courses/{course_id}")
async def remove_course_from_catalog(catalog_id: int, course_id: str, admin: dict = Depends(require_admin)):
    check_catalog(catalog_id)
    check_admin_manages(admin["sub"], course_id)
    cursor.execute(
        "DELETE FROM CourseEntry WHERE CatalogID = :cat AND CourseID = :cid",
        cat=catalog_id, cid=course_id,
    )
    if cursor.rowcount == 0:
        conn.rollback()
        raise HTTPException(status_code=404, detail="That course is not in this catalog")
    log_admin_action(admin["sub"], catalog_id, f"REMOVE {course_id}")
    conn.commit()
    return {"message": "Course removed from catalog"}