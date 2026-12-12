"""Hello for Texzel: a placeholder extension. It logs how many open tasks a recording has each time one of its tasks is confirmed.

It reads tasks from the Texzel server and calls no other service, so it needs one data scope and no network host.
"""

from texzel_ext import Extension, Health

ext = Extension()


@ext.on("task.confirmed")
def on_confirmed(ctx, event) -> None:
    recording = event.payload.get("recording_id")
    open_tasks = ctx.api.get("/api/v1/tasks", params={"state": "open"}).json()
    count = len([t for t in open_tasks if t.get("recording_id") == recording])
    ctx.log.info(f"Recording {recording} has {count} open tasks.")


@ext.test
def check(ctx) -> Health:
    return Health.ok()
