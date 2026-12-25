import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from backend import server


class FakeDatabase(SimpleNamespace):
    def __getitem__(self, name):
        return getattr(self, name)


def test_database_proxy_requires_binding():
    proxy = server.DatabaseProxy()

    with pytest.raises(RuntimeError, match="unavailable"):
        _ = proxy.leads

    database = FakeDatabase(leads="leads-collection")

    proxy.bind(database)

    assert proxy.leads == "leads-collection"
    assert proxy["leads"] == "leads-collection"

    with pytest.raises(RuntimeError, match="already bound"):
        proxy.bind(database)

    proxy.unbind(FakeDatabase())

    assert proxy.leads == "leads-collection"

    proxy.unbind(database)

    with pytest.raises(RuntimeError, match="unavailable"):
        _ = proxy.leads


def test_lifespan_starts_workers_and_closes_client(monkeypatch):
    async def run_test():
        assert server.db._database is None

        monkeypatch.setenv(
            "MONGO_URL", "mongodb://localhost:27017"
        )
        monkeypatch.setenv("DB_NAME", "manaj_test")

        database = FakeDatabase(leads=object())

        class FakeClient:
            def __init__(self):
                self.admin = SimpleNamespace(
                    command=AsyncMock(return_value={"ok": 1})
                )
                self.close = AsyncMock()

            def __getitem__(self, name):
                assert name == "manaj_test"
                return database

        client = FakeClient()
        factory_calls = {}

        def fake_client_factory(uri, **kwargs):
            factory_calls["uri"] = uri
            factory_calls["kwargs"] = kwargs
            return client

        monkeypatch.setattr(
            server, "AsyncMongoClient", fake_client_factory
        )

        async def indexes_ready():
            return True

        monkeypatch.setattr(
            server, "ensure_indexes", indexes_ready
        )

        worker_started = asyncio.Event()
        worker_cancelled = asyncio.Event()

        async def fake_notification_worker(active_db):
            assert active_db is server.db
            worker_started.set()

            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                worker_cancelled.set()
                raise

        monkeypatch.setattr(
            server, "notification_worker", fake_notification_worker
        )

        app = SimpleNamespace(state=SimpleNamespace())

        async with server.lifespan(app):
            await asyncio.wait_for(
                worker_started.wait(), timeout=1
            )

            await app.state.index_task

            assert app.state.indexes_ready is True
            assert server.db.leads is database.leads

            client.admin.command.assert_awaited_once_with("ping")

            assert factory_calls["uri"] == (
                "mongodb://localhost:27017"
            )
            assert factory_calls["kwargs"]["maxPoolSize"] == 30
            assert factory_calls["kwargs"]["serverSelectionTimeoutMS"] == 3000

        assert worker_cancelled.is_set()
        client.close.assert_awaited_once()
        assert server.db._database is None

    asyncio.run(run_test())


def test_lifespan_closes_client_when_database_ping_fails(monkeypatch):
    async def run_test():
        assert server.db._database is None

        monkeypatch.setenv(
            "MONGO_URL", "mongodb://localhost:27017"
        )
        monkeypatch.setenv("DB_NAME", "manaj_test")

        database = FakeDatabase()

        class FakeClient:
            def __init__(self):
                self.admin = SimpleNamespace(
                    command=AsyncMock(
                        side_effect=RuntimeError("Database unavailable")
                    )
                )
                self.close = AsyncMock()

            def __getitem__(self, name):
                return database

        client = FakeClient()

        monkeypatch.setattr(
            server,
            "AsyncMongoClient",
            lambda *args, **kwargs: client,
        )

        worker = AsyncMock()

        monkeypatch.setattr(
            server, "notification_worker", worker
        )

        app = SimpleNamespace(state=SimpleNamespace())

        with pytest.raises(
            RuntimeError, match="Database unavailable"
        ):
            async with server.lifespan(app):
                pytest.fail(
                    "Application should not start after a failed ping"
                )

        worker.assert_not_called()
        client.close.assert_awaited_once()
        assert server.db._database is None

    asyncio.run(run_test())