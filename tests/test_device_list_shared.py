import datetime
import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1]))

from moduly.apps.dashboard import device_list_shared
from moduly.mereni.elektromery.database.models import Elektromer_areal_Zarizeni
from moduly.mereni.manometry.database.models import Manometr_areal_Zarizeni
from services.api.services.dashboard_auth import AuthorizationError
from services.api.services.device_admin import (
    create_device_admin,
    update_device_admin,
)


def test_build_create_fields_skips_auto_primary_key():
    fields = device_list_shared.build_create_fields(device_list_shared.DEVICE_LIST_CONFIGS["manometry"])
    field_attrs = [field.attr for field in fields]

    assert "fid" not in field_attrs
    assert "vetev" not in field_attrs
    assert "seriove_cislo" in field_attrs
    assert next(field for field in fields if field.attr == "seriove_cislo").required is True


def test_build_edit_fields_skips_primary_key():
    vodomery_fields = device_list_shared.build_edit_fields(device_list_shared.DEVICE_LIST_CONFIGS["vodomery"])
    manometry_fields = device_list_shared.build_edit_fields(device_list_shared.DEVICE_LIST_CONFIGS["manometry"])

    assert "identifikace" not in [field.attr for field in vodomery_fields]
    assert "fid" not in [field.attr for field in manometry_fields]
    assert "vetev" not in [field.attr for field in manometry_fields]
    assert "seriove_cislo" in [field.attr for field in manometry_fields]


def test_non_editable_device_list_columns_remain_visible_but_skip_forms():
    config = device_list_shared.DEVICE_LIST_CONFIGS["manometry"]

    assert "vetev" in [column.attr for column in config.columns]
    assert "vetev" not in [field.attr for field in device_list_shared.build_create_fields(config)]
    assert "vetev" not in [field.attr for field in device_list_shared.build_edit_fields(config)]


def test_meter_device_list_forms_include_node_id():
    for meter_key in ("vodomery", "plynomery", "elektromery", "kalorimetry"):
        create_fields = device_list_shared.build_create_fields(device_list_shared.DEVICE_LIST_CONFIGS[meter_key])
        edit_fields = device_list_shared.build_edit_fields(device_list_shared.DEVICE_LIST_CONFIGS[meter_key])

        assert "node_id" in [field.attr for field in create_fields]
        assert "node_id" in [field.attr for field in edit_fields]


def test_primary_key_attr_requires_single_primary_key():
    assert device_list_shared._primary_key_attr(Elektromer_areal_Zarizeni) == "identifikace"
    assert device_list_shared._primary_key_attr(Manometr_areal_Zarizeni) == "fid"


def test_coerce_form_value_parses_bigint_and_datetime():
    assert device_list_shared._coerce_form_value(Elektromer_areal_Zarizeni, "EAN", "859 123") == 859123
    assert device_list_shared._coerce_form_value(Elektromer_areal_Zarizeni, "node_id", "42") == 42
    assert device_list_shared._coerce_form_value(
        Elektromer_areal_Zarizeni,
        "platnost_od",
        "20.05.2026 13:45",
    ) == datetime.datetime(2026, 5, 20, 13, 45)


def test_coerce_form_value_rejects_invalid_required_value():
    with pytest.raises(ValueError, match="povinné"):
        device_list_shared._coerce_form_value(Manometr_areal_Zarizeni, "seriove_cislo", "")


def test_create_device_admin_requires_admin():
    with pytest.raises(AuthorizationError):
        create_device_admin(
            type("User", (), {"is_admin": False})(),
            meter_key="vodomery",
            form_values={},
        )


def test_update_device_admin_requires_admin():
    with pytest.raises(AuthorizationError):
        update_device_admin(
            type("User", (), {"is_admin": False})(),
            meter_key="vodomery",
            primary_key_value="V-1",
            form_values={},
        )


def test_full_dataframe_height_scales_with_visible_rows():
    assert device_list_shared._full_dataframe_height(0) == device_list_shared.DATAFRAME_MIN_HEIGHT_PX
    assert device_list_shared._full_dataframe_height(2) == device_list_shared.DATAFRAME_MIN_HEIGHT_PX
    assert device_list_shared._full_dataframe_height(20) > device_list_shared.DATAFRAME_MIN_HEIGHT_PX
