# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_power_action
short_description: Perform Redfish power actions on a Cisco CIMC-managed server
description:
  - Invokes C(ComputerSystem.Reset) with a caller-selected reset type.
  - Supports optional waiting on a returned task URI.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
  reset_type:
    description:
      - Redfish reset type to request.
    type: str
    default: GracefulRestart
  wait:
    description:
      - Wait for a returned task to complete.
    type: bool
    default: false
  wait_timeout:
    description:
      - Timeout in seconds when waiting for task completion.
    type: int
    default: 900
  wait_interval:
    description:
      - Polling interval in seconds when waiting for task completion.
    type: int
    default: 10
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Reboot the host
  cisco.cimc.cimc_power_action:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    reset_type: GracefulRestart
"""

RETURN = r"""
response:
  description: Action response payload.
  returned: always
  type: dict
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, find_task_uri, get_common_argument_spec
from ansible_collections.cisco.cimc.plugins.module_utils.cimc_tasks import wait_for_task


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        system_id=dict(type="str", default="1"),
        reset_type=dict(type="str", default="GracefulRestart"),
        wait=dict(type="bool", default=False),
        wait_timeout=dict(type="int", default=900),
        wait_interval=dict(type="int", default=10),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True, msg="Power action skipped in check mode")

    path = "/redfish/v1/Systems/{0}/Actions/ComputerSystem.Reset".format(module.params["system_id"])
    response = client.request("POST", path, payload={"ResetType": module.params["reset_type"]})

    result = {"changed": True, "response": response}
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
