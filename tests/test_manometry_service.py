from __future__ import annotations

from types import SimpleNamespace

from services.api.services import manometry as manometry_service


class _QueryRecorder:
    def __init__(self, result: object | None = None) -> None:
        self.result = result

    def filter(self, *args: object) -> "_QueryRecorder":
        return self

    def order_by(self, *args: object) -> "_QueryRecorder":
        return self

    def first(self) -> object | None:
        return self.result


class _SessionRecorder:
    def __init__(self) -> None:
        self.queried_column_keys: tuple[str, ...] = ()

    def query(self, *columns: object) -> _QueryRecorder:
        self.queried_column_keys = tuple(str(getattr(column, "key", "")) for column in columns)
        return _QueryRecorder(
            SimpleNamespace(
                seriove_cislo="SN-1",
                objekt="B",
                mistnost="101",
                patro="1",
                vetev="test",
                foto=None,
            )
        )


def test_manometry_device_metadata_query_does_not_require_missing_id_column() -> None:
    session = _SessionRecorder()

    device = manometry_service._load_device_metadata(session, "B_M1")

    assert device is not None
    assert session.queried_column_keys == (
        "seriove_cislo",
        "objekt",
        "mistnost",
        "patro",
        "vetev",
        "foto",
    )
    assert "id" not in session.queried_column_keys
