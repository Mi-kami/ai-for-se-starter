import json

import pytest

from src.common.config import Settings, settings_load


def _write(tmp_path, data):
    p = tmp_path / "settings.json"
    p.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
    return str(p)


REQUIRED = {"database_url": "postgres://db/app", "gateway_url": "https://gw.example"}


def test_loads_all_fields_with_casting(tmp_path):
    path = _write(tmp_path, {**REQUIRED, "gateway_timeout_s": 2, "cache_ttl_s": "60",
                             "supported_currencies": ["GBP", "JPY"], "environment": "prod"})
    s = settings_load(path)
    assert s == Settings(database_url="postgres://db/app", gateway_url="https://gw.example",
                         gateway_timeout_s=2.0, cache_ttl_s=60,
                         supported_currencies=("GBP", "JPY"), environment="prod")
    assert isinstance(s.gateway_timeout_s, float)
    assert isinstance(s.supported_currencies, tuple)


def test_optional_fields_use_dataclass_defaults(tmp_path):
    s = settings_load(_write(tmp_path, REQUIRED))
    assert s.gateway_timeout_s == 5.0
    assert s.cache_ttl_s == 300
    assert s.supported_currencies == ("GBP", "EUR", "USD")
    assert s.environment == "local"


@pytest.mark.parametrize("missing", ["database_url", "gateway_url"])
def test_missing_required_key_raises_keyerror(tmp_path, missing):
    data = {k: v for k, v in REQUIRED.items() if k != missing}
    with pytest.raises(KeyError, match=missing):
        settings_load(_write(tmp_path, data))


def test_unknown_key_rejected(tmp_path):
    with pytest.raises(ValueError, match="cache_ttl"):
        settings_load(_write(tmp_path, {**REQUIRED, "cache_ttl": 10}))


def test_invalid_json_raises_valueerror(tmp_path):
    with pytest.raises(ValueError, match="invalid JSON"):
        settings_load(_write(tmp_path, "{not json"))


def test_non_object_json_rejected(tmp_path):
    with pytest.raises(ValueError, match="JSON object"):
        settings_load(_write(tmp_path, "[1, 2]"))


def test_missing_file_raises_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError):
        settings_load(str(tmp_path / "nope.json"))
