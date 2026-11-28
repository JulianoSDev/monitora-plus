"""Seed demonstrativo reproduzível para contingência offline local da apresentação.

Cria contas fictícias (estudante + monitores nas 6 disciplinas) e horários futuros
para demonstração sem internet ou sem túnel Cloudflare.

Segurança:
- Exige opt-in explícito: MONITORA_DEMO_SEED=1
- RECUSA executar se JWT_COOKIE_SECURE=True (proteção contra uso em produção HTTPS)
- Não cria nenhum bypass de autenticação; usa o fluxo real de bcrypt/PostgreSQL.
"""

import os
import sys
from datetime import date, time, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text

from app_factory import create_app
from extensions import bcrypt, db
from seed import OFFERINGS

DEMO_MONITORS = [
    ("off-ihc", "Ana Beatriz Nogueira", "2026101", "monitor.ihc@demo.local"),
    ("off-es", "Carlos Eduardo Lima", "2026102", "monitor.es@demo.local"),
    ("off-aoc", "Rafael Mendes Rocha", "2026103", "monitor.aoc@demo.local"),
    ("off-md", "Larissa Silva Costa", "2026104", "monitor.md@demo.local"),
    ("off-alg", "Pedro Henrique Alves", "2026105", "monitor.alg@demo.local"),
    ("off-ing", "Mariana Torres Dias", "2026106", "monitor.ing@demo.local"),
]

DEMO_STUDENT = ("Estudante Demonstração", "2026999", "aluno.demo@demo.local", "Eng. Software · 1º A")
DEMO_PASSWORD = os.getenv("MONITORA_DEMO_PASSWORD", "DemoMonitora2026")

DEMO_BANDS = [
    (time(14, 0), time(14, 40)),
    (time(15, 0), time(15, 40)),
    (time(16, 30), time(17, 10)),
    (time(18, 30), time(19, 10)),
]


def main() -> None:
    if os.getenv("MONITORA_DEMO_SEED") != "1":
        raise SystemExit("Defina MONITORA_DEMO_SEED=1 para confirmar a carga de dados fictícios locais.")

    app = create_app()
    if app.config.get("JWT_COOKIE_SECURE"):
        raise SystemExit("Recusado: seed_demo_offline.py só pode ser executado em ambiente HTTP local (JWT_COOKIE_SECURE=False).")

    with app.app_context():
        existing_off = {r[0] for r in db.session.execute(text("SELECT id FROM offerings")).all()}
        missing = [o["id"] for o in OFFERINGS if o["id"] not in existing_off]
        if missing:
            raise SystemExit(f"Execute 'python seed.py' antes. Disciplinas ausentes: {missing}")

        pw_hash = bcrypt.generate_password_hash(DEMO_PASSWORD).decode("utf-8")

        # 1. Estudante demonstrativo
        name, ra, email, course = DEMO_STUDENT
        db.session.execute(
            text(
                """
                INSERT INTO users (role, name, ra, email, password_hash, course)
                VALUES ('student', :name, :ra, :email, :ph, :course)
                ON CONFLICT (ra) DO NOTHING
                """
            ),
            {"name": name, "ra": ra, "email": email, "ph": pw_hash, "course": course},
        )

        # 2. Monitores e horários futuros nas 6 disciplinas
        today = date.today()
        created_slots = 0
        for idx, (off_id, m_name, m_ra, m_email) in enumerate(DEMO_MONITORS):
            row = db.session.execute(
                text(
                    """
                    INSERT INTO users (role, name, ra, email, password_hash, offering_id)
                    VALUES ('monitor', :name, :ra, :email, :ph, :off)
                    ON CONFLICT (ra) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id
                    """
                ),
                {"name": m_name, "ra": m_ra, "email": m_email, "ph": pw_hash, "off": off_id},
            ).mappings().one()
            monitor_id = row["id"]

            for day_offset in (1, 2, 4, 6):
                slot_day = today + timedelta(days=day_offset)
                st, et = DEMO_BANDS[(idx + day_offset) % len(DEMO_BANDS)]
                res = db.session.execute(
                    text(
                        """
                        INSERT INTO slots (offering_id, created_by, date, start_time, end_time, capacity)
                        VALUES (:off, :cb, :d, :st, :et, 4)
                        ON CONFLICT DO NOTHING
                        RETURNING id
                        """
                    ),
                    {"off": off_id, "cb": monitor_id, "d": slot_day, "st": st, "et": et},
                ).first()
                if res:
                    created_slots += 1

        db.session.commit()
        print("OK: ambiente demonstrativo local pronto.")
        print(f"  - Horários futuros criados: {created_slots}")
        print(f"  - Estudante demo: matrícula {DEMO_STUDENT[1]} | e-mail {DEMO_STUDENT[2]} | senha {DEMO_PASSWORD}")
        print(f"  - Monitor IHC demo: matrícula {DEMO_MONITORS[0][2]} | e-mail {DEMO_MONITORS[0][3]} | senha {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
