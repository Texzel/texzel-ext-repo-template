from texzel_ext.testing import Harness

from hello import ext


def open_tasks():
    return [
        {"id": 1, "text": "Send Priya the budget report", "recording_id": "r1", "done": False},
        {"id": 2, "text": "Book the room", "recording_id": "r1", "done": False},
        {"id": 3, "text": "Another recording", "recording_id": "r2", "done": False},
    ]


def test_a_confirmed_task_logs_the_open_tasks_of_its_recording():
    h = Harness(ext)
    h.api.get("https://texzel.test/api/v1/tasks?state=open").respond(200, json=open_tasks())
    outcome = h.fire("task.confirmed")
    assert outcome.ok
    assert ("info", "Recording r1 has 2 open tasks.") in h.logs


def test_a_second_delivery_of_the_same_event_changes_nothing():
    h = Harness(ext)
    h.api.get("https://texzel.test/api/v1/tasks?state=open").respond(200, json=open_tasks())
    first, second = h.fire_twice("task.confirmed")
    assert first.ok and second.ok
    assert h.state == {}


def test_the_test_button_is_ok():
    assert Harness(ext).test().state == "ok"
