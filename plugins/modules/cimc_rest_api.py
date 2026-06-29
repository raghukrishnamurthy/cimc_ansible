# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_rest_api
short_description: Run raw Redfish and OEM REST requests against Cisco CIMC
description:
  - Sends arbitrary Redfish or Cisco OEM requests to a CIMC endpoint.
  - This is the escape-hatch module for capabilities that do not yet have a dedicated module.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  path:
    description:
      - Absolute Redfish path such as C(/redfish/v1/Systems/1).
      - Full URLs are also accepted.
    type: str
    required: true
  method:
    description:
      - HTTP method to use.
    type: str
    choices: [GET, POST, PATCH, PUT, DELETE]
    default: GET
  payload:
    description:
      - JSON payload for mutable methods.
    type: dict
  query:
    description:
      - Optional query parameters.
    type: dict
  wait:
    description:
      - Wait for a returned Redfish task to complete when a task URI is present in the response.
    type: bool
    default: false
  wait_timeout:
    description:
      - Timeout in seconds when waiting for a task.
    type: int
    default: 900
  wait_interval:
    description:
      - Polling interval in seconds when waiting for a task.
    type: int
    default: 10
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Query service root
  cisco.cimc.cimc_rest_api:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    path: /redfish/v1

- name: Run an OEM action
  cisco.cimc.cimc_rest_api:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    method: POST
    path: /redfish/v1/CiscoInstall/Actions/Update
    payload:
      ImageUri: "http://repo.example/cimc.iso"
"""

RETURN = r"""
response:
  description: Raw HTTP response details.
  returned: always
  type: dict
task:
  description: Task wait result when wait is enabled.
  returned: when supported
  type: dict
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, find_task_uri, get_common_argument_spec
from ansible_collections.cisco.cimc.plugins.module_utils.cimc_tasks import wait_for_task


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        path=dict(type="str", required=True),
        method=dict(type="str", default="GET", choices=["GET", "POST", "PATCH", "PUT", "DELETE"]),
        payload=dict(type="dict"),
        query=dict(type="dict"),
        wait=dict(type="bool", default=False),
        wait_timeout=dict(type="int", default=900),
        wait_interval=dict(type="int", default=10),
    )

    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    if module.check_mode and module.params["method"] != "GET":
        module.exit_json(changed=True, skipped_request=True, msg="Request skipped in check mode")

    response = client.request(
        module.params["method"],
        module.params["path"],
        payload=module.params.get("payload"),
        query=module.params.get("query"),
    )

    result = {
        "changed": module.params["method"] != "GET",
        "response": response,
    }

    if module.params["wait"]:
        task_uri = find_task_uri(response)
        if task_uri:
            result["task"] = wait_for_task(
                client,
                task_uri,
                timeout=module.params["wait_timeout"],
                interval=module.params["wait_interval"],
            )

    module.exit_json(**result)


if __name__ == "__main__":
    main()
