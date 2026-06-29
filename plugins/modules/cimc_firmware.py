# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_firmware
short_description: Run firmware update workflows on Cisco CIMC
description:
  - Supports standard Redfish C(SimpleUpdate) and Cisco OEM C(UCSUpdate) firmware workflows.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  command:
    description:
      - Firmware workflow to run.
    type: str
    choices: [simple_update, ucs_update]
    default: simple_update
  image_uri:
    description:
      - Image URI for C(simple_update).
    type: str
  image_repository:
    description:
      - Image repository or HSU bundle location for C(ucs_update).
    type: str
  transfer_protocol:
    description:
      - Transfer protocol.
    type: str
  targets:
    description:
      - Inventory target URIs.
    type: list
    elements: str
  username:
    description:
      - Remote repository username for firmware content access.
    type: str
  password:
    description:
      - Remote repository password for firmware content access.
    type: str
    no_log: true
  apply_time:
    description:
      - Apply timing for OEM UCS updates.
    type: str
  force_update:
    description:
      - Force update where supported.
    type: bool
  exclude_targets:
    description:
      - Redfish target types to exclude from OEM UCS updates.
    type: list
    elements: str
  payload:
    description:
      - Extra raw fields to merge into the request body.
    type: dict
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
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, find_task_uri, get_common_argument_spec, strip_none
from ansible_collections.cisco.cimc.plugins.module_utils.cimc_tasks import wait_for_task


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        command=dict(type="str", choices=["simple_update", "ucs_update"], default="simple_update"),
        image_uri=dict(type="str"),
        image_repository=dict(type="str"),
        transfer_protocol=dict(type="str"),
        targets=dict(type="list", elements="str"),
        username=dict(type="str"),
        password=dict(type="str", no_log=True),
        apply_time=dict(type="str"),
        force_update=dict(type="bool"),
        exclude_targets=dict(type="list", elements="str"),
        payload=dict(type="dict"),
        wait=dict(type="bool", default=False),
        wait_timeout=dict(type="int", default=1800),
        wait_interval=dict(type="int", default=10),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    command = module.params["command"]
    if module.check_mode:
        module.exit_json(changed=True, command=command, skipped_request=True)

    if command == "simple_update":
        path = "/redfish/v1/UpdateService/Actions/UpdateService.SimpleUpdate"
        payload = strip_none(
            {
                "ImageURI": module.params.get("image_uri"),
                "TransferProtocol": module.params.get("transfer_protocol"),
                "Targets": module.params.get("targets"),
                "Username": module.params.get("username"),
                "Password": module.params.get("password"),
            }
        )
    else:
        path = "/redfish/v1/UpdateService/Actions/Oem/CiscoUCSExtensions.UCSUpdate"
        payload = strip_none(
            {
                "ImageRepository": module.params.get("image_repository"),
                "TransferProtocol": module.params.get("transfer_protocol"),
                "Targets": module.params.get("targets"),
                "Username": module.params.get("username"),
                "Password": module.params.get("password"),
                "ApplyTime": module.params.get("apply_time"),
                "ForceUpdate": module.params.get("force_update"),
                "ExcludeTargets": module.params.get("exclude_targets"),
            }
        )

    if module.params.get("payload"):
        payload.update(module.params["payload"])

    response = client.request("POST", path, payload=payload)
    result = {"changed": True, "command": command, "response": response}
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
