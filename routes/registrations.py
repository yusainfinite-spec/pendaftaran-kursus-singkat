from flask import Blueprint, flash, redirect, render_template, request, url_for
import pymysql

from db import get_db_connection
from validators import map_integrity_error, validate_registration_form

registrations_bp = Blueprint("registrations", __name__)


def _fetch_course_options(conn):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                c.id,
                c.kode_kursus,
                c.nama_kursus,
                c.kuota,
                COUNT(r.id) AS jumlah_terdaftar,
                (c.kuota - COUNT(r.id)) AS sisa_kuota
            FROM courses c
            LEFT JOIN registrations r ON r.course_id = c.id
            GROUP BY c.id
            ORDER BY c.tanggal_mulai ASC, c.nama_kursus ASC
            """
        )
        return cur.fetchall()


@registrations_bp.route("/pendaftaran", methods=["GET"])
def list_registrations():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    r.id,
                    r.course_id,
                    r.nama_peserta,
                    r.nim_identitas,
                    r.no_hp,
                    r.email,
                    r.status,
                    r.waktu_daftar,
                    c.kode_kursus,
                    c.nama_kursus,
                    c.tanggal_mulai
                FROM registrations r
                INNER JOIN courses c ON c.id = r.course_id
                ORDER BY r.waktu_daftar DESC, r.id DESC
                """
            )
            registrations = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "registrations/list.html",
        registrations=registrations,
    )


@registrations_bp.route("/pendaftaran/daftar", methods=["GET", "POST"])
def create_registration():
    conn = get_db_connection()
    try:
        course_options = _fetch_course_options(conn)

        if request.method == "GET":
            preselected_course = request.args.get("course_id", "").strip()
            initial_data = {"course_id": preselected_course} if preselected_course else {}
            return render_template(
                "registrations/form.html",
                course_options=course_options,
                form_data=initial_data,
                errors={},
            )

        cleaned, errors = validate_registration_form(request.form, conn)
        if errors:
            return (
                render_template(
                    "registrations/form.html",
                    course_options=course_options,
                    form_data=request.form,
                    errors=errors,
                ),
                400,
            )

        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO registrations (
                    course_id, nama_peserta, nim_identitas, no_hp, email, status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    cleaned["course_id"],
                    cleaned["nama_peserta"],
                    cleaned["nim_identitas"],
                    cleaned["no_hp"],
                    cleaned["email"],
                    "Terdaftar",
                ),
            )
        conn.commit()
    except pymysql.err.IntegrityError as err:
        conn.rollback()
        errors = map_integrity_error(err, entity="registration")
        course_options = _fetch_course_options(conn)
        return (
            render_template(
                "registrations/form.html",
                course_options=course_options,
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
        f"Pendaftaran atas nama {cleaned['nama_peserta']} berhasil disimpan.",
        "success",
    )
    return redirect(url_for("registrations.list_registrations"))
