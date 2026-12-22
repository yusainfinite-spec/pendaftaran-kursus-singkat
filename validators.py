from datetime import datetime
import re

ALLOWED_CATEGORIES = (
    "Pemrograman",
    "Desain",
    "Data",
    "Bahasa",
    "Bisnis Digital",
)

COURSE_CODE_RE = re.compile(r"^[A-Za-z0-9-]+$")
NIM_RE = re.compile(r"^[A-Za-z0-9]+$")
PHONE_RE = re.compile(r"^08[0-9]{8,13}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_course_form(form_data, conn):
    errors = {}

    kode_kursus = (form_data.get("kode_kursus") or "").strip().upper()
    nama_kursus = (form_data.get("nama_kursus") or "").strip()
    kategori = (form_data.get("kategori") or "").strip()
    instruktur = (form_data.get("instruktur") or "").strip()
    tanggal_mulai = (form_data.get("tanggal_mulai") or "").strip()
    kuota_raw = (form_data.get("kuota") or "").strip()
    biaya_raw = (form_data.get("biaya") or "").strip()
    deskripsi = (form_data.get("deskripsi") or "").strip()

    if not kode_kursus:
        errors["kode_kursus"] = "Kode kursus wajib diisi."
    elif not (3 <= len(kode_kursus) <= 20):
        errors["kode_kursus"] = "Kode kursus harus 3 sampai 20 karakter."
    elif not COURSE_CODE_RE.match(kode_kursus):
        errors["kode_kursus"] = "Kode kursus hanya boleh berisi huruf, angka, dan tanda hubung (-)."

    if not nama_kursus:
        errors["nama_kursus"] = "Nama kursus wajib diisi."
    elif not (5 <= len(nama_kursus) <= 100):
        errors["nama_kursus"] = "Nama kursus harus 5 sampai 100 karakter."

    if not kategori:
        errors["kategori"] = "Kategori kursus wajib dipilih."
    elif kategori not in ALLOWED_CATEGORIES:
        errors["kategori"] = "Kategori tidak termasuk pilihan yang diperbolehkan."

    if not instruktur:
        errors["instruktur"] = "Nama instruktur wajib diisi."
    elif not (3 <= len(instruktur) <= 100):
        errors["instruktur"] = "Nama instruktur harus 3 sampai 100 karakter."

    if not tanggal_mulai:
        errors["tanggal_mulai"] = "Tanggal mulai kursus wajib diisi."
    else:
        try:
            datetime.strptime(tanggal_mulai, "%Y-%m-%d")
        except ValueError:
            errors["tanggal_mulai"] = "Format tanggal mulai tidak valid."

    kuota = 0
    if not kuota_raw:
        errors["kuota"] = "Kuota peserta wajib diisi."
    else:
        try:
            kuota = int(kuota_raw)
            if kuota <= 0 or kuota > 500:
                errors["kuota"] = "Kuota peserta harus lebih dari 0 dan maksimal 500."
        except ValueError:
            errors["kuota"] = "Kuota peserta harus berupa angka bulat."

    biaya = 0
    if biaya_raw == "":
        errors["biaya"] = "Biaya kursus wajib diisi (isi 0 jika gratis)."
    else:
        try:
            biaya = int(biaya_raw)
            if biaya < 0:
                errors["biaya"] = "Biaya kursus tidak boleh bernilai negatif."
            elif biaya > 50000000:
                errors["biaya"] = "Biaya kursus maksimal Rp 50.000.000."
        except ValueError:
            errors["biaya"] = "Biaya kursus harus berupa angka bulat."

    if len(deskripsi) > 1000:
        errors["deskripsi"] = "Deskripsi maksimal 1000 karakter."

    if "kode_kursus" not in errors:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM courses WHERE kode_kursus = %s", (kode_kursus,))
            if cur.fetchone():
                errors["kode_kursus"] = f"Kode kursus '{kode_kursus}' sudah terdaftar."

    cleaned = {
        "kode_kursus": kode_kursus,
        "nama_kursus": nama_kursus,
        "kategori": kategori,
        "instruktur": instruktur,
        "tanggal_mulai": tanggal_mulai,
        "kuota": kuota,
        "biaya": biaya,
        "deskripsi": deskripsi,
    }
    return cleaned, errors


def validate_registration_form(form_data, conn):
    errors = {}

    course_id_raw = (form_data.get("course_id") or "").strip()
    nama_peserta = (form_data.get("nama_peserta") or "").strip()
    nim_identitas = (form_data.get("nim_identitas") or "").strip()
    no_hp = (form_data.get("no_hp") or "").strip()
    email = (form_data.get("email") or "").strip().lower()

    course_id = None
    if not course_id_raw:
        errors["course_id"] = "Kelas kursus wajib dipilih."
    else:
        try:
            course_id = int(course_id_raw)
            if course_id <= 0:
                errors["course_id"] = "Pilihan kelas kursus tidak valid."
        except ValueError:
            errors["course_id"] = "Pilihan kelas kursus tidak valid."

    if not nama_peserta:
        errors["nama_peserta"] = "Nama lengkap peserta wajib diisi."
    elif not (3 <= len(nama_peserta) <= 100):
        errors["nama_peserta"] = "Nama peserta harus 3 sampai 100 karakter."

    if not nim_identitas:
        errors["nim_identitas"] = "NIM atau nomor identitas wajib diisi."
    elif not (5 <= len(nim_identitas) <= 20):
        errors["nim_identitas"] = "NIM atau nomor identitas harus 5 sampai 20 karakter."
    elif not NIM_RE.match(nim_identitas):
        errors["nim_identitas"] = "NIM atau nomor identitas hanya boleh berisi huruf dan angka tanpa spasi."

    if not no_hp:
        errors["no_hp"] = "Nomor HP wajib diisi."
    elif not PHONE_RE.match(no_hp):
        errors["no_hp"] = "Nomor HP harus 10 sampai 15 digit angka dan diawali '08'."

    if not email:
        errors["email"] = "Alamat email wajib diisi."
    elif len(email) > 100 or not EMAIL_RE.match(email):
        errors["email"] = "Format email tidak valid."

    if course_id is not None and "course_id" not in errors:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, kode_kursus, nama_kursus, kuota FROM courses WHERE id = %s",
                (course_id,),
            )
            selected_course = cur.fetchone()

            if not selected_course:
                errors["course_id"] = "Kelas kursus yang dipilih tidak ditemukan."
            else:
                cur.execute(
                    "SELECT COUNT(*) AS total FROM registrations WHERE course_id = %s",
                    (course_id,),
                )
                registered_count = cur.fetchone()["total"]
                if registered_count >= selected_course["kuota"]:
                    errors["course_id"] = (
                        f"Pendaftaran ditolak: kuota kelas {selected_course['kode_kursus']} "
                        f"({selected_course['nama_kursus']}) sudah penuh "
                        f"({registered_count}/{selected_course['kuota']})."
                    )

                if "email" not in errors:
                    cur.execute(
                        "SELECT id FROM registrations WHERE course_id = %s AND email = %s",
                        (course_id, email),
                    )
                    if cur.fetchone():
                        errors["email"] = "Email ini sudah terdaftar pada kelas kursus tersebut."

                if "nim_identitas" not in errors:
                    cur.execute(
                        "SELECT id FROM registrations WHERE course_id = %s AND nim_identitas = %s",
                        (course_id, nim_identitas),
                    )
                    if cur.fetchone():
                        errors["nim_identitas"] = "NIM/Identitas ini sudah terdaftar pada kelas kursus tersebut."

    cleaned = {
        "course_id": course_id,
        "nama_peserta": nama_peserta,
        "nim_identitas": nim_identitas,
        "no_hp": no_hp,
        "email": email,
    }
    return cleaned, errors


def map_integrity_error(err, entity):
    message = str(err)
    if entity == "course":
        if "uq_courses_kode" in message or "Duplicate entry" in message:
            return {"kode_kursus": "Kode kursus sudah terdaftar."}
        return {"_general": "Data kelas kursus gagal disimpan karena melanggar aturan database."}

    if "uq_registration_course_email" in message:
        return {"email": "Email ini sudah terdaftar pada kelas kursus tersebut."}
    if "uq_registration_course_nim" in message:
        return {"nim_identitas": "NIM/Identitas ini sudah terdaftar pada kelas kursus tersebut."}
    if "fk_registrations_course" in message:
        return {"course_id": "Kelas kursus yang dipilih tidak valid."}
    return {"_general": "Data pendaftaran gagal disimpan karena melanggar aturan database."}
