
from client.http_client import HTTPClient


def main():

    # Connect to the local AlertNet server.
    client = HTTPClient(
        host="127.0.0.1",
        port=8081
    )

    print("\n--- TEST 1: SERVER STATUS ---")

    response = client.get_status()
    print(response)

    print("\n--- TEST 2: REGISTER MONITOR ---")

    response = client.register_device(
        "CLIENT_TEST_A",
        "MONITOR"
    )
    print(response)

    print("\n--- TEST 3: REGISTER RECEIVER ---")

    response = client.register_device(
        "CLIENT_TEST_B",
        "RECEIVER"
    )
    print(response)

    print("\n--- TEST 4: SEND FIRE ALARM ---")

    response = client.send_alert(
        device_id="CLIENT_TEST_A",
        alarm_type="FIRE_ALARM",
        confidence=0.95
    )

    print(response)

    if response["status_code"] != 201:
        print("Alert creation failed.")
        return

    alert_id = response["data"]["alert"]["alert_id"]

    print("\nGenerated Alert ID:", alert_id)

    print("\n--- TEST 5: RECEIVER GETS EVENTS ---")

    response = client.get_events(after_event_id=0)
    print(response)

    print("\n--- TEST 6: ACKNOWLEDGE ALERT ---")

    response = client.acknowledge_alert(
        alert_id,
        "CLIENT_TEST_B"
    )
    print(response)

    print("\n--- TEST 7: RESOLVE ALERT ---")

    response = client.resolve_alert(
        alert_id,
        "CLIENT_TEST_B"
    )
    print(response)

    print("\n--- TEST 8: GET FINAL EVENTS ---")

    response = client.get_events(after_event_id=0)
    print(response)

    print("\nAll HTTP Client tests completed.")


if __name__ == "__main__":
    main()
