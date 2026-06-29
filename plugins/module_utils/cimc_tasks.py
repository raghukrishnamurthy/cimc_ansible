# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import time


TASK_COMPLETE_STATES = {"completed", "ok", "success", "succeeded"}
TASK_ERROR_STATES = {"exception", "killed", "cancelled", "warning", "critical", "error", "failed"}


def get_task_state(task_body):
    if not isinstance(task_body, dict):
        return None

    for key in ("TaskState", "JobState", "Status", "State"):
        value = task_body.get(key)
        if isinstance(value, str):
            return value.lower()
    return None


def get_task_percent(task_body):
    if not isinstance(task_body, dict):
        return None
    value = task_body.get("PercentComplete")
    if isinstance(value, (int, float)):
        return int(value)
    return None


def summarize_task(task_body):
    if not isinstance(task_body, dict):
        return {}
    messages = []
    for entry in task_body.get("Messages", []) or []:
        if not isinstance(entry, dict):
            continue
        messages.append(
            {
                "message_id": entry.get("MessageId"),
                "message": entry.get("Message"),
                "severity": entry.get("Severity"),
                "resolution": entry.get("Resolution"),
            }
        )
    return {
        "id": task_body.get("Id"),
        "name": task_body.get("Name"),
        "state": get_task_state(task_body),
        "percent_complete": get_task_percent(task_body),
        "start_time": task_body.get("StartTime"),
        "end_time": task_body.get("EndTime"),
        "messages": messages,
    }


def wait_for_task(client, task_uri, timeout=900, interval=10):
    deadline = time.time() + timeout
    history = []

    while time.time() < deadline:
        response = client.request("GET", task_uri)
        body = response.get("json") or {}
        state = get_task_state(body)
        history.append(
            {
                "task_uri": task_uri,
                "state": state,
                "status": response["status"],
                "percent_complete": get_task_percent(body),
            }
        )

        if state in TASK_COMPLETE_STATES:
            return {
                "completed": True,
                "failed": False,
                "response": response,
                "history": history,
                "summary": summarize_task(body),
            }
        if state in TASK_ERROR_STATES:
            return {
                "completed": True,
                "failed": True,
                "response": response,
                "history": history,
                "summary": summarize_task(body),
            }

        time.sleep(interval)

    return {
        "completed": False,
        "failed": False,
        "response": response,
        "history": history,
        "summary": summarize_task(body),
    }
