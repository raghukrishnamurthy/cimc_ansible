# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_tech_support_action
short_description: Export tech-support bundles from Cisco CIMC
description:
  - Wraps the Cisco OEM C(ExportTechSupport) action exposed by the CIMC manager.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Redfish manager identifier.
    type: str
    default: CIMC
  protocol:
    description:
      - Remote transfer protocol.
    type: str
    required: true
  remote_hostname:
    description:
      - Remote export host.
    type: str
    required: true
  remote_filename:
    description:
      - Remote filename for the tech-support archive.
    type: str
    required: true
  remote_path:
    description:
      - Optional remote path.
    type: str
  payload:
    description:
      - Additional raw fields to merge into the OEM action request.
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
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, find_task_uri, get_common_argument_spec, merge_desired, strip_none
from ansible_collections.cisco.cimc.plugins.module_utils.cimc_tasks import wait_for_task


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        manager_id=dict(type="str", default="CIMC"),
        protocol=dict(type="str", required=True),
        remote_hostname=dict(type="str", required=True),
        remote_filename=dict(type="str", required=True),
        remote_path=dict(type="str"),
        payload=dict(type="dict"),
        wait=dict(type="bool", default=False),
        wait_timeout=dict(type="int", default=1800),
        wait_interval=dict(type="int", default=10),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    desired = strip_none(
        {
            "Protocol": module.params["protocol"],
            "RemoteHostname": module.params["remote_hostname"],
            "RemoteFilename": module.params["remote_filename"],
            "RemotePath": module.params.get("remote_path"),
        }
    )
    if module.params.get("payload"):
        desired = merge_desired(desired, module.params["payload"])

    if module.check_mode:
        module.exit_json(changed=True, desired=desired, skipped_request=True)

    path = "/redfish/v1/Managers/{0}/Actions/Oem/CiscoUCSExtensions.ExportTechSupport".format(module.params["manager_id"])
    response = client.request("POST", path, payload=desired)
    result = dict(changed=True, response=response, desired=desired)
    if module.params["wait"]:
        task_uri = find_task_uri(response)
        if task_uri:
            result["task"] = wait_for_task(client, task_uri, timeout=module.params["wait_timeout"], interval=module.params["wait_interval"])
    module.exit_json(**result)


if __name__ == "__main__":
    main()
