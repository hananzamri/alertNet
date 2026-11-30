
from server.alert_manager import AlertManager


def test_create_alert():
    manager = AlertManager()

    result = manager.create_alert(
        "DEVICE_A",
        "FIRE_ALARM",
        0.95
    )

    assert result["success"] is True
    assert result["alert"]["status"] == "ACTIVE"
    assert result["alert"]["alarm_type"] == "FIRE_ALARM"


def test_alert_has_unique_id():
    manager = AlertManager()

    first = manager.create_alert(
        "DEVICE_A", "FIRE_ALARM", 0.95
    )
    second = manager.create_alert(
        "DEVICE_A", "SECURITY_ALARM", 0.90
    )

    assert first["alert"]["alert_id"] != second["alert"]["alert_id"]


def test_invalid_alarm_type():
    manager = AlertManager()

    result = manager.create_alert(
        "DEVICE_A", "UNKNOWN_ALARM", 0.95
    )

    assert result["success"] is False


def test_acknowledge_alert():
    manager = AlertManager()

    created = manager.create_alert(
        "DEVICE_A", "FIRE_ALARM", 0.95
    )

    alert_id = created["alert"]["alert_id"]

    result = manager.acknowledge_alert(
        alert_id, "DEVICE_B"
    )

    assert result["success"] is True
    assert result["alert"]["status"] == "ACKNOWLEDGED"
    assert result["alert"]["acknowledged_by"] == "DEVICE_B"


def test_resolve_alert():
    manager = AlertManager()

    created = manager.create_alert(
        "DEVICE_A", "FIRE_ALARM", 0.95
    )

    alert_id = created["alert"]["alert_id"]

    manager.acknowledge_alert(alert_id, "DEVICE_B")

    result = manager.resolve_alert(
        alert_id, "DEVICE_B"
    )

    assert result["success"] is True
    assert result["alert"]["status"] == "RESOLVED"


def test_cannot_resolve_active_alert():
    manager = AlertManager()

    created = manager.create_alert(
        "DEVICE_A", "FIRE_ALARM", 0.95
    )

    alert_id = created["alert"]["alert_id"]

    result = manager.resolve_alert(
        alert_id, "DEVICE_B"
    )

    assert result["success"] is False


def test_event_tracking():
    manager = AlertManager()

    created = manager.create_alert(
        "DEVICE_A", "FIRE_ALARM", 0.95
    )

    alert_id = created["alert"]["alert_id"]

    manager.acknowledge_alert(alert_id, "DEVICE_B")

    result = manager.get_events(after_event_id=0)

    assert result["success"] is True
    assert len(result["events"]) == 2
    assert result["events"][0]["event_type"] == "ALERT_CREATED"
    assert result["events"][1]["event_type"] == "ALERT_ACKNOWLEDGED"
    assert result["next_cursor"] == 2


def test_invalid_confidence():
    manager = AlertManager()

    result = manager.create_alert(
        "DEVICE_A", "FIRE_ALARM", 1.5
    )

    assert result["success"] is False
