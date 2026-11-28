from sqlalchemy import text

from api.common import SLOT_DURATION_MINUTES, now_local
from extensions import bcrypt, db


class OfferingService:
    @staticmethod
    def list_offerings() -> list[dict]:
        """Disciplinas com monitores cadastrados e total de vagas livres em horários futuros."""
        now = now_local()
        rows = db.session.execute(
            text(
                """
                WITH monitor_agg AS (
                    SELECT offering_id, array_agg(name ORDER BY name) AS monitors
                    FROM users
                    WHERE role = 'monitor' AND offering_id IS NOT NULL
                    GROUP BY offering_id
                ),
                future_slots AS (
                    SELECT s.id, s.offering_id, s.capacity
                    FROM slots s
                    WHERE s.deleted_at IS NULL
                      AND s.date >= :today
                      AND (s.date + s.start_time) > :now
                ),
                booking_counts AS (
                    SELECT b.slot_id, COUNT(*) AS occupied
                    FROM bookings b
                    JOIN future_slots fs ON fs.id = b.slot_id
                    WHERE b.status = 'Confirmado'
                    GROUP BY b.slot_id
                ),
                remaining_agg AS (
                    SELECT fs.offering_id,
                           CAST(SUM(GREATEST(fs.capacity - COALESCE(bc.occupied, 0), 0)) AS integer) AS remaining_total
                    FROM future_slots fs
                    LEFT JOIN booking_counts bc ON bc.slot_id = fs.id
                    GROUP BY fs.offering_id
                )
                SELECT o.id, o.subject, o.short_subject, o.title, o.mode, o.location, o.short_location,
                       COALESCE(ma.monitors, CAST('{}' AS text[])) AS monitors,
                       COALESCE(ra.remaining_total, 0) AS remaining_total
                FROM offerings o
                LEFT JOIN monitor_agg ma ON ma.offering_id = o.id
                LEFT JOIN remaining_agg ra ON ra.offering_id = o.id
                ORDER BY o.subject
                """
            ),
            {"today": now.date(), "now": now},
        ).mappings().all()

        offerings = []
        for row in rows:
            item = dict(row)
            item["monitors"] = list(item["monitors"] or [])
            item["duration_minutes"] = SLOT_DURATION_MINUTES
            offerings.append(item)
        return offerings

    @staticmethod
    def check_professor_code(code_hash: str, code: str) -> bool:
        """Confere o código do professor (o bcrypt rejeita entradas acima de 72 bytes)."""
        cleaned = (code or "").strip().upper()
        if not cleaned or len(cleaned.encode("utf-8")) > 72:
            return False
        return bcrypt.check_password_hash(code_hash, cleaned)
