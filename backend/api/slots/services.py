from datetime import date, datetime, time, timedelta

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from api.common import (
    SLOT_DURATION_MINUTES,
    TIME_BANDS,
    WEEKDAY_NAMES,
    ServiceError,
    clean_text,
    now_local,
    transactional,
)
from api.offerings.services import OfferingService
from extensions import db

MAX_DAYS_AHEAD = 365


class SlotService:
    @staticmethod
    def time_fields(slot_date: date, start: time, end: time) -> dict:
        """Campos de data/hora no formato que a API devolve (também usado por schedules)."""
        start_s, end_s = start.strftime("%H:%M"), end.strftime("%H:%M")
        return {
            "date": slot_date.isoformat(),
            "day_name": WEEKDAY_NAMES[slot_date.weekday()],
            "start_time": start_s,
            "end_time": end_s,
            "time": f"{start_s} - {end_s}",
        }

    @staticmethod
    def serialize(row) -> dict:
        capacity = row["capacity"]
        occupied = row["occupied"]
        return {
            "id": row["id"],
            "offering_id": row["offering_id"],
            **SlotService.time_fields(row["date"], row["start_time"], row["end_time"]),
            "capacity": capacity,
            "occupied": occupied,
            "remaining": max(0, capacity - occupied),
        }

    @staticmethod
    def list_slots(offering_id: str | None = None, limit: int = 200, offset: int = 0) -> list[dict]:
        """Horários futuros (opcionalmente de uma disciplina), com vagas ocupadas/livres."""
        now = now_local()
        where_extra = " AND s.offering_id = :off" if offering_id else ""
        sql = f"""
            WITH active_slots AS (
                SELECT s.id, s.offering_id, s.date, s.start_time, s.end_time, s.capacity
                FROM slots s
                WHERE s.deleted_at IS NULL
                  AND s.date >= :today
                  AND (s.date + s.start_time) > :now
                  {where_extra}
                ORDER BY s.date, s.start_time, s.id
                LIMIT :limit OFFSET :offset
            ),
            booking_counts AS (
                SELECT b.slot_id, COUNT(*) AS occupied
                FROM bookings b
                JOIN active_slots a ON a.id = b.slot_id
                WHERE b.status = 'Confirmado'
                GROUP BY b.slot_id
            )
            SELECT a.id, a.offering_id, a.date, a.start_time, a.end_time, a.capacity,
                   CAST(COALESCE(bc.occupied, 0) AS integer) AS occupied
            FROM active_slots a
            LEFT JOIN booking_counts bc ON bc.slot_id = a.id
            ORDER BY a.date, a.start_time, a.id
        """
        params: dict = {"today": now.date(), "now": now, "limit": limit, "offset": offset}
        if offering_id:
            params["off"] = offering_id

        rows = db.session.execute(text(sql), params).mappings().all()
        return [SlotService.serialize(r) for r in rows]

    @staticmethod
    @transactional
    def delete(user: dict, slot_id: int) -> None:
        # Mesmo lock usado ao reservar/reconfirmar. Preserva reservas históricas.
        slot = db.session.execute(
            text("SELECT id, offering_id FROM slots WHERE id = :id "
                 "AND deleted_at IS NULL FOR UPDATE"), {"id": slot_id},
        ).mappings().first()
        if not slot:
            raise ServiceError("Horário não encontrado.", 404)
        if slot["offering_id"] != user["offering_id"]:
            raise ServiceError("Você só pode excluir horários da sua disciplina.", 403)
        if db.session.execute(
            text("SELECT 1 FROM bookings WHERE slot_id = :id "
                 "AND status = 'Confirmado' LIMIT 1"), {"id": slot_id},
        ).first():
            raise ServiceError("Não é possível excluir um horário com agendamentos confirmados.", 409)
        db.session.execute(
            text("UPDATE slots SET deleted_at = now() WHERE id = :id"), {"id": slot_id},
        )

    @staticmethod
    @transactional
    def publish(user: dict, data: dict) -> dict:
        """Monitor publica um horário na disciplina à qual está vinculado."""
        date_raw = clean_text(data.get("date"))
        time_raw = clean_text(data.get("time"))
        professor_code = clean_text(data.get("professor_code"))
        capacity_raw = data.get("capacity")

        errors: dict[str, str] = {}

        slot_date = None
        if not date_raw:
            errors["date"] = "Selecione a data do atendimento."
        else:
            try:
                slot_date = date.fromisoformat(date_raw)
            except ValueError:
                errors["date"] = "Data inválida. Use o formato AAAA-MM-DD."

        start = None
        if time_raw not in TIME_BANDS:
            errors["time"] = "Selecione um horário válido: " + ", ".join(TIME_BANDS) + "."
        else:
            start = time.fromisoformat(time_raw.split(" - ")[0])

        capacity = None
        if isinstance(capacity_raw, bool):
            capacity = None
        elif isinstance(capacity_raw, int):
            capacity = capacity_raw
        elif isinstance(capacity_raw, str) and capacity_raw.strip().isdigit():
            capacity = int(capacity_raw.strip())
        if capacity is None or not 1 <= capacity <= 15:
            errors["capacity"] = "Informe um limite entre 1 e 15 vagas."

        if not professor_code:
            errors["professor_code"] = "Informe o código autorizado pelo docente."

        if slot_date and start and "date" not in errors and "time" not in errors:
            now = now_local()
            if slot_date < now.date():
                errors["date"] = "Não é possível publicar horário em data passada."
            elif datetime.combine(slot_date, start) <= now:
                errors["time"] = "Este horário já passou. Escolha outro."
            elif slot_date > now.date() + timedelta(days=MAX_DAYS_AHEAD):
                errors["date"] = "A data está distante demais (máximo de 1 ano)."

        if errors:
            raise ServiceError("Dados inválidos. Corrija os campos destacados.", 422, errors)

        offering = db.session.execute(
            text("SELECT professor_code_hash FROM offerings WHERE id = :id"),
            {"id": user["offering_id"]},
        ).mappings().first()
        # Libera a conexão PG antes do bcrypt
        db.session.rollback()

        if not offering or not OfferingService.check_professor_code(
            offering["professor_code_hash"], professor_code
        ):
            raise ServiceError(
                "Código do professor inválido para esta disciplina.",
                403,
                {"professor_code": "Código do professor inválido para esta disciplina."},
            )

        end = (datetime.combine(slot_date, start) + timedelta(minutes=SLOT_DURATION_MINUTES)).time()
        try:
            row = db.session.execute(
                text(
                    """
                    INSERT INTO slots (offering_id, created_by, date, start_time, end_time, capacity)
                    VALUES (:off, :uid, :d, :st, :et, :cap)
                    RETURNING id, offering_id, date, start_time, end_time, capacity, 0 AS occupied
                    """
                ),
                {
                    "off": user["offering_id"],
                    "uid": user["id"],
                    "d": slot_date,
                    "st": start,
                    "et": end,
                    "cap": capacity,
                },
            ).mappings().one()
        except IntegrityError as err:
            raise ServiceError(
                "Já existe um horário publicado para esta disciplina neste dia e faixa.",
                409,
                {"time": "Já existe um horário publicado neste dia e faixa."},
            ) from err

        return SlotService.serialize(row)
