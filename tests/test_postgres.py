"""Integrationstest mit einer ausschliesslich für Tests vorgesehenen PostgreSQL-Datenbank."""

import os
import time
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import make_conninfo

from app.repository import PostgresGradeRepository


@pytest.fixture
def postgres_dsn():
    dsn = os.getenv("CDS212_TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("CDS212_TEST_DATABASE_URL für eine separate Testdatenbank setzen")

    schema = f"cds212_test_{uuid4().hex}"
    identifier = sql.Identifier(schema)
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(identifier))
        try:
            yield make_conninfo(dsn, options=f"-c search_path={schema} -c statement_timeout=15000")
        finally:
            conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(identifier))


def test_parallel_schema_initialization(postgres_dsn):
    """Zwei Instanzen warten auf den DDL-Lock und teilen danach denselben Datenbestand."""

    def create_grade(course):
        repo = PostgresGradeRepository(postgres_dsn)
        try:
            assert repo.healthy()
            return repo.add(course, 5.5, 4)
        finally:
            repo._pool.close()

    workers = 2
    waiting = 0
    # Den Lock beim Teststart absichtlich belegen: Ohne Sperre in der App
    # kann der Test nicht allein durch zufällig günstiges Scheduling bestehen.
    with ThreadPoolExecutor(max_workers=workers) as executor:
        with psycopg.connect(postgres_dsn) as blocker:
            blocker.execute("SELECT pg_advisory_xact_lock(212, 1)")
            futures = [executor.submit(create_grade, f"Test {n}") for n in range(workers)]
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                waiting = blocker.execute(
                    """
                    SELECT count(*) FROM pg_locks
                    WHERE locktype = 'advisory' AND NOT granted
                      AND classid = 212 AND objid = 1 AND objsubid = 2
                      AND database = (SELECT oid FROM pg_database
                                      WHERE datname = current_database())
                    """
                ).fetchone()[0]
                if waiting == workers or any(f.done() for f in futures):
                    break
                time.sleep(0.05)
        # Der Kontext hat den Lock freigegeben, bevor auf die Worker gewartet wird.
        assert waiting == workers, "Parallele Initialisierungen warten nicht auf den DDL-Lock"
        grades = [f.result(timeout=20) for f in futures]

    repo = PostgresGradeRepository(postgres_dsn)
    try:
        assert repo.list() == sorted(grades, key=lambda grade: grade.id)
        for grade in grades:
            assert repo.get(grade.id) == grade
            assert repo.delete(grade.id)
            assert repo.get(grade.id) is None
        assert repo.list() == []
    finally:
        repo._pool.close()
