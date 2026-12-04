
from interface.alert_history import AlertHistory


def make_data(alert_id="A1", status="ACTIVE"):
    return {
        "alert_id": alert_id,
        "alarm_type": "FIRE_ALARM",
        "source_device": "DEVICE_A",
        "confidence": 0.95,
        "timestamp": "2026-12-04T10:30:00+00:00",
        "status": status,
        "acknowledged_by": ""
    }


def test_add_alert():
    history = AlertHistory()

    alert = history.add(make_data())

    assert history.has("A1")
    assert alert["status"] == "ACTIVE"
    assert alert["alarm_type"] == "FIRE_ALARM"


def test_update_status():
    history = AlertHistory()
    history.add(make_data())

    history.update_status("A1", "ACKNOWLEDGED", "DEVICE_C")

    alert = history.get("A1")
    assert alert["status"] == "ACKNOWLEDGED"
    assert alert["acknowledged_by"] == "DEVICE_C"


def test_newest_alert_first():
    history = AlertHistory()
    history.add(make_data("A1"))
    history.add(make_data("A2"))

    alerts = history.get_all()

    assert [alert["alert_id"] for alert in alerts] == ["A2", "A1"]


def test_missing_timestamp_uses_current_time():
    history = AlertHistory()
    data = make_data()
    del data["timestamp"]

    alert = history.add(data)

    assert alert["timestamp"] != ""
