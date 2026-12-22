from flask import Blueprint, render_template

from db import get_db_connection

summary_bp = Blueprint("summary", __name__)


@summary_bp.route("/ringkasan", methods=["GET"])
def index():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*) AS total_courses,
                    COALESCE(SUM(kuota), 0) AS total_quota
                FROM courses
                """
            )
            course_stats = cur.fetchone()

            cur.execute("SELECT COUNT(*) AS total_registrations FROM registrations")
            reg_stats = cur.fetchone()

            cur.execute(
                """
                SELECT
                    c.id,
                    c.kode_kursus,
                    c.nama_kursus,
                    c.kategori,
                    c.kuota,
                    COUNT(r.id) AS jumlah_terdaftar,
                    (c.kuota - COUNT(r.id)) AS sisa_kuota
                FROM courses c
                LEFT JOIN registrations r ON r.course_id = c.id
                GROUP BY c.id
                ORDER BY jumlah_terdaftar DESC, c.kode_kursus ASC
                """
            )
            per_course = cur.fetchall()

            cur.execute(
                """
                SELECT
                    c.kategori,
                    COUNT(DISTINCT c.id) AS jumlah_kelas,
                    COUNT(r.id) AS jumlah_peserta
                FROM courses c
                LEFT JOIN registrations r ON r.course_id = c.id
                GROUP BY c.kategori
                ORDER BY jumlah_peserta DESC, c.kategori ASC
                """
            )
            per_category = cur.fetchall()
    finally:
        conn.close()

    total_courses = int(course_stats["total_courses"] or 0)
    total_quota = int(course_stats["total_quota"] or 0)
    total_registrations = int(reg_stats["total_registrations"] or 0)
    remaining_seats = total_quota - total_registrations
    full_courses = sum(1 for item in per_course if item["sisa_kuota"] <= 0)

    return render_template(
        "summary.html",
        total_courses=total_courses,
        total_registrations=total_registrations,
        total_quota=total_quota,
        remaining_seats=remaining_seats,
        full_courses=full_courses,
        per_course=per_course,
        per_category=per_category,
    )
