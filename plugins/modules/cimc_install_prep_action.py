# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_install_prep_action
short_description: Prepare OS install workflows on Cisco CIMC
description:
  - Wraps the OEM C(PrepareOSInstall) action on UpdateService.
  - Uses a raw payload model because the CIMC schema is broad and install-mode specific.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  payload:
    description:
      - Full PrepareOSInstall request body.
    type: dict
    required: true
  wait:
    description:
      - Wait for returned task completion.
    type: bool
    default: false
  wait_timeout:
    description:
      - Timeout in seconds for task polling.
    type: int
    default: 1800
  wait_interval:
    description:
      - Poll interval in seconds.
    type: int
    default: 10
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, find_task_uri, get_common_argument_spec
from ansible_collections.cisco.cimc.plugins.module_utils.cimc_tasks import wait_for_task


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        payload=dict(type="dict", required=True),
        wait=dict(type="bool", default=False),
        wait_timeout=dict(type="int", default=1800),
        wait_interval=dict(type="int", default=10),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)
    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True)
    response = client.request(
        "POST",
        "/redfish/v1/UpdateService/Actions/Oem/CiscoUCSExtensions.PrepareOSInstall",
        payload=module.params["payload"],
    )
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
