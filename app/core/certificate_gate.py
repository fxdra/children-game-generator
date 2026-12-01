"""Aturan kelayakan Certificate GameAnak.

Certificate tersedia jika minimal 6 dari 8 aktivitas dalam satu package
sudah dikonfirmasi selesai oleh orang tua.
"""

TOTAL_ACTIVITIES = 8
CERTIFICATE_MINIMUM = 6


def get_certificate_status(confirmed_activity_ids, total_activities=TOTAL_ACTIVITIES):
    """Kembalikan status kelayakan Certificate berdasarkan ID aktivitas unik."""
    if total_activities != TOTAL_ACTIVITIES:
        raise ValueError(f"GameAnak saat ini menggunakan paket {TOTAL_ACTIVITIES} aktivitas.")

    confirmed = {str(activity_id) for activity_id in confirmed_activity_ids if activity_id}
    confirmed_count = len(confirmed)

    return {
        "total_activities": TOTAL_ACTIVITIES,
        "confirmed_count": confirmed_count,
        "required_count": CERTIFICATE_MINIMUM,
        "remaining_count": max(0, CERTIFICATE_MINIMUM - confirmed_count),
        "eligible": confirmed_count >= CERTIFICATE_MINIMUM,
    }
