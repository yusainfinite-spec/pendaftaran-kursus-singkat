from flask import Blueprint, flash, redirect, render_template, request, url_for
import pymysql

from db import get_db_connection
from validators import ALLOWED_CATEGORIES, map_integrity_error, validate_course_form

courses_bp = Blueprint("courses", __name__)


@courses_bp.route("/kursus", methods=["GET"])
def list_courses():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    c.id,
                    c.kode_kursus,
                    c.nama_kursus,
                    c.kategori,
                    c.instruktur,
                    c.tanggal_mulai,
                    c.kuota,
                    c.biaya,
                    COUNT(r.id) AS jumlah_terdaftar,
                    (c.kuota - COUNT(r.id)) AS sisa_kuota
                FROM courses c
                LEFT JOIN registrations r ON r.course_id = c.id
                GROUP BY c.id
                ORDER BY c.tanggal_mulai ASC, c.id DESC
                """
            )
            courses = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "courses/list.html",
        courses=courses,
        categories=ALLOWED_CATEGORIES,
    )


@courses_bp.route("/kursus/tambah", methods=["GET", "POST"])
def create_course():
    if request.method == "GET":
        return render_template(
            "courses/form.html",
            categories=ALLOWED_CATEGORIES,
            form_data={},
            errors={},
        )

    conn = get_db_connection()
    try:
        cleaned, errors = validate_course_form(request.form, conn)
        if errors:
            return (
                render_template(
                    "courses/form.html",
                    categories=ALLOWED_CATEGORIES,
                    form_data=request.form,
                    errors=errors,
                ),
                400,
            )

        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO courses (
                    kode_kursus, nama_kursus, kategori, instruktur,
                    tanggal_mulai, kuota, biaya, deskripsi
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    cleaned["kode_kursus"],
                    cleaned["nama_kursus"],
                    cleaned["kategori"],
                    cleaned["instruktur"],
                    cleaned["tanggal_mulai"],
                    cleaned["kuota"],
                    cleaned["biaya"],
                    cleaned["deskripsi"],
                ),
            )
        conn.commit()
    except pymysql.err.IntegrityError as err:
        conn.rollback()
        errors = map_integrity_error(err, entity="course")
        return (
            render_template(
                "courses/form.html",
                categories=ALLOWED_CATEGORIES,
                form_data=request.form,
                errors=errors,
            ),
            400,
        )
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    flash(
        f"Kelas kursus {cleaned['kode_kursus']} ({cleaned['nama_kursus']}) berhasil ditambahkan.",
        "success",
    )
    return redirect(url_for("courses.list_courses"))
