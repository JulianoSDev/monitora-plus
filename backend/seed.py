"""Cria as tabelas (se não existirem) e insere os dados essenciais: as 6 disciplinas e seus códigos.

Uso:
    python seed.py                 # cria tabelas e insere/atualiza as disciplinas (idempotente)
    python seed.py --update-codes  # também sobrescreve os códigos dos professores já gravados

Sem a opção --update-codes, rodar de novo NÃO altera os códigos que já estão no banco.
Os códigos abaixo são os do protótipo do front: troque pelos reais antes de ir para produção.
"""

import json
import os
import sys

from flask import current_app
from sqlalchemy import text

from app_factory import create_app
from extensions import bcrypt, db

OFFERINGS = [
    {
        "id": "off-ihc",
        "subject": "Interação Humano-Computador",
        "short_subject": "IHC",
        "title": "Heurísticas, Usabilidade e Protótipos (90h/a)",
        "mode": "Presencial / Online",
        "location": "Sala 104 · Bloco A / Virtual",
        "short_location": "Sala 104 · Presencial / Online",
        "code": "IHC026",
    },
    {
        "id": "off-es",
        "subject": "Introdução à Engenharia de Software",
        "short_subject": "Eng. Software",
        "title": "Requisitos, Casos de Uso e Processos (72h/a)",
        "mode": "Presencial",
        "location": "Presencial · Sala 201, Bloco A",
        "short_location": "Sala 201 · Presencial",
        "code": "ESW026",
    },
    {
        "id": "off-aoc",
        "subject": "Arquitetura e Organização de Computadores",
        "short_subject": "Arq. Computadores",
        "title": "Sistemas Numéricos, Portas Lógicas e ULA (54h/a)",
        "mode": "Presencial",
        "location": "Presencial · Lab Hardware, Bloco C",
        "short_location": "Lab Hardware · Presencial",
        "code": "AOC026",
    },
    {
        "id": "off-md",
        "subject": "Matemática Discreta",
        "short_subject": "Mat. Discreta",
        "title": "Conjuntos, Relações, Grafos e Indução (54h/a)",
        "mode": "Online",
        "location": "Online · Sala Virtual Acadêmica",
        "short_location": "Sala Virtual · Online",
        "code": "MAT026",
    },
    {
        "id": "off-alg",
        "subject": "Algoritmo e Programação",
        "short_subject": "Algoritmos",
        "title": "Vetores, Matrizes e Lógica em Python (54h/a)",
        "mode": "Presencial",
        "location": "Presencial · Lab 02, Bloco B",
        "short_location": "Lab 02 · Presencial",
        "code": "ALG026",
    },
    {
        "id": "off-ing",
        "subject": "Introdução à Língua Inglesa",
        "short_subject": "Língua Inglesa",
        "title": "Leitura Técnica e Vocabulário de Computação (54h/a)",
        "mode": "Online",
        "location": "Online · Sala Virtual Acadêmica",
        "short_location": "Sala Virtual · Online",
        "code": "ING026",
    },
]


def seed(update_codes: bool = False, create_all: bool = False) -> None:
    raw_codes = os.getenv("PROFESSOR_CODES_JSON")
    codes = json.loads(raw_codes) if raw_codes else {}
    if not isinstance(codes, dict):
        raise ValueError("PROFESSOR_CODES_JSON deve ser um objeto JSON.")
    secure_mode = bool(current_app.config["JWT_COOKIE_SECURE"])
    if secure_mode and not all(off["id"] in codes for off in OFFERINGS):
        raise ValueError("Configure PROFESSOR_CODES_JSON com seis códigos privados para HTTPS.")

    prototype_codes = {off["code"].upper() for off in OFFERINGS}
    for off in OFFERINGS:
        code = codes.get(off["id"], off["code"])
        if not isinstance(code, str) or not code.strip() or len(code.strip().encode("utf-8")) > 72:
            raise ValueError("Código de professor deve ser texto não vazio de até 72 bytes.")
        cleaned = code.strip().upper()
        if secure_mode and (cleaned.startswith("TROQUE") or cleaned in prototype_codes):
            raise ValueError(
                f"Código inseguro/placeholder para {off['id']} em produção HTTPS. Gere códigos privados."
            )

    if create_all:
        db.create_all()

    existing_ids = {
        row[0] for row in db.session.execute(text("SELECT id FROM offerings")).all()
    }

    insert_sql = text(
        """
        INSERT INTO offerings
            (id, subject, short_subject, title, mode, location, short_location, professor_code_hash)
        VALUES
            (:id, :subject, :short_subject, :title, :mode, :location, :short_location, :code_hash)
        """
    )
    update_sql = text(
        f"""
        UPDATE offerings
        SET subject = :subject,
            short_subject = :short_subject,
            title = :title,
            mode = :mode,
            location = :location,
            short_location = :short_location
            {", professor_code_hash = :code_hash" if update_codes else ""}
        WHERE id = :id
        """
    )

    for off in OFFERINGS:
        params = {k: v for k, v in off.items() if k != "code"}
        if off["id"] not in existing_ids:
            code = codes.get(off["id"], off["code"]).strip().upper()
            params["code_hash"] = bcrypt.generate_password_hash(code).decode("utf-8")
            db.session.execute(insert_sql, params)
        else:
            if update_codes:
                code = codes.get(off["id"], off["code"]).strip().upper()
                params["code_hash"] = bcrypt.generate_password_hash(code).decode("utf-8")
            db.session.execute(update_sql, params)

    db.session.commit()
    print(f"OK: {len(OFFERINGS)} disciplinas gravadas.")


if __name__ == "__main__":
    with create_app().app_context():
        seed(
            update_codes="--update-codes" in sys.argv,
            create_all="--create-all" in sys.argv,
        )
