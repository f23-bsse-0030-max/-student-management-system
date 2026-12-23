import sqlite3

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app.database import get_db_connection, get_placeholder

main = Blueprint("main", __name__)


@main.route("/")
def index():
    connection = get_db_connection()
    students = connection.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    connection.close()
    return render_template("index.html", students=students)


@main.route("/add", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()

    if not name or not email or not course:
        flash("All fields are required.")
        return redirect(url_for("main.index"))

    connection = get_db_connection()
    p = get_placeholder()

    try:
        connection.execute(
            f"INSERT INTO students (name, email, course) VALUES ({p}, {p}, {p})",
            (name, email, course)
        )
        connection.commit()
        flash("Student added successfully!")
    except (sqlite3.IntegrityError, Exception) as error:
        connection.rollback()
        if "unique" in str(error).lower() or "duplicate" in str(error).lower():
            flash("Email already exists.")
        else:
            raise
    finally:
        connection.close()

    return redirect(url_for("main.index"))


@main.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    connection = get_db_connection()
    p = get_placeholder()

    student = connection.execute(
        f"SELECT * FROM students WHERE id = {p}", (student_id,)
    ).fetchone()

    if student is None:
        connection.close()
        abort(404)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()

        if not name or not email or not course:
            connection.close()
            flash("All fields are required.")
            return redirect(url_for("main.edit_student", student_id=student_id))

        try:
            connection.execute(
                f"UPDATE students SET name = {p}, email = {p}, course = {p} WHERE id = {p}",
                (name, email, course, student_id)
            )
            connection.commit()
            flash("Student updated successfully!")
        except Exception as error:
            connection.rollback()
            if "unique" in str(error).lower() or "duplicate" in str(error).lower():
                flash("Email already belongs to another student.")
            else:
                raise
        finally:
            connection.close()

        return redirect(url_for("main.index"))

    connection.close()
    return render_template("edit.html", student=student)


@main.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    connection = get_db_connection()
    p = get_placeholder()

    connection.execute(
        f"DELETE FROM students WHERE id = {p}", (student_id,)
    )
    connection.commit()
    connection.close()

    flash("Student deleted successfully!")
    return redirect(url_for("main.index"))
