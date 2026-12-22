from flask import Blueprint, render_template, request

from db import get_db_connection
from validators import ALLOWED_CATEGORIES

search_detail_bp = Blueprint("search_detail", __name__)


@search_detail_bp.route("/kursus/cari", methods=["GET"])
def search_courses():
    q = request.args.get("q", "").strip()
    kategori = request.args.get("kategori", "").strip()

    conditions = []
    params = []

    if q:
        like_term = f"%{q}%"
        conditions.append(
            "(c.kode_kursus LIKE %s OR c.nama_kursus LIKE %s OR c.instruktur LIKE %s)"
        )
        params.extend([like_term, like_term, like_term])

    if kategori:
        conditions.append("c.kategori = %s")
        params.append(kategori)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    sql = f"""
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
        {where_clause}
        GROUP BY c.id
        ORDER BY c.tanggal_mulai ASC, c.id DESC
    """

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, tuple(params))
            courses = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "courses/search.html",
        courses=courses,
        categories=ALLOWED_CATEGORIES,
        q=q,
        selected_kategori=kategori,
        has_filter=bool(q or kategori),
    )


@search_detail_bp.route("/kursus/<int:course_id>", methods=["GET"])
def course_detail(course_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    c.*,
                    COUNT(r.id) AS jumlah_terdaftar,
                    (c.kuota - COUNT(r.id)) AS sisa_kuota
                FROM courses c
                LEFT JOIN registrations r ON r.course_id = c.id
                WHERE c.id = %s
                GROUP BY c.id
                """,
                (course_id,),
            )
            course = cur.fetchone()

            if not course:
                return (
                    render_template(
                        "errors/404.html",
                        message=f"Kelas kursus dengan ID {course_id} tidak ditemukan.",
                    ),
                    404,
                )

            cur.execute(
                """
                SELECT id, nama_peserta, nim_identitas, no_hp, email, status, waktu_daftar
                FROM registrations
                WHERE course_id = %s
                ORDER BY waktu_daftar ASC, id ASC
                """,
                (course_id,),
            )
            participants = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "courses/detail.html",
        course=course,
        participants=participants,
    )


@search_detail_bp.route("/pendaftaran/<int:registration_id>", methods=["GET"])
def registration_detail(registration_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    r.*,
                    c.kode_kursus,
                    c.nama_kursus,
                    c.kategori,
                    c.instruktur,
                    c.tanggal_mulai,
                    c.biaya
                FROM registrations r
                INNER JOIN courses c ON c.id = r.course_id
                WHERE r.id = %s
                """,
                (registration_id,),
            )
            registration = cur.fetchone()
    finally:
        conn.close()

    if not registration:
        return (
            render_template(
                "errors/404.html",
                message=f"Data pendaftaran dengan ID {registration_id} tidak ditemukan.",
            ),
            404,
        )

    return render_template(
        "registrations/detail.html",
        registration=registration,
    )
