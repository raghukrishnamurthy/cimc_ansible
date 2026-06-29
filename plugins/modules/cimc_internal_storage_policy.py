# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_internal_storage_policy
short_description: Manage Cisco internal storage actions on CIMC
description:
  - Wraps Cisco internal storage resources such as FlexMMC reset-to-default workflows.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Manager identifier.
    type: str
    default: CIMC
  storage_id:
    description:
      - Internal storage identifier.
    type: str
    default: FlexMMC
  command:
    description:
      - Internal storage command to run.
    type: str
    choices: [reset_to_default, get_partition, get_file]
    default: reset_to_default
  partition_name:
    description:
      - FlexMMC partition name such as C(IMCImages) or C(UserFiles).
    type: str
  file_name:
    description:
      - Optional Cisco file resource name under the partition.
    type: str
  payload:
    description:
      - Optional action request payload.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        manager_id=dict(type="str", default="CIMC"),
        storage_id=dict(type="str", default="FlexMMC"),
        command=dict(type="str", choices=["reset_to_default", "get_partition", "get_file"], default="reset_to_default"),
        partition_name=dict(type="str"),
        file_name=dict(type="str"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)
    base = "/redfish/v1/Managers/{0}/Oem/CiscoInternalStorage/{1}".format(module.params["manager_id"], module.params["storage_id"])
    if module.params["command"] == "get_partition":
        if not module.params.get("partition_name"):
            module.fail_json(msg="partition_name is required when command=get_partition")
        path = base + "/CiscoPartition/{0}".format(module.params["partition_name"])
        module.exit_json(changed=False, partition=client.get_json_optional(path), path=path)
    if module.params["command"] == "get_file":
        if not module.params.get("partition_name") or not module.params.get("file_name"):
            module.fail_json(msg="partition_name and file_name are required when command=get_file")
        path = base + "/CiscoPartition/{0}/CiscoFile/{1}".format(module.params["partition_name"], module.params["file_name"])
        module.exit_json(changed=False, file=client.get_json_optional(path), path=path)
    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True)
    response = client.request("POST", base + "/Actions/CiscoInternalStorage.ResetToDefault", payload=module.params.get("payload") or {})
    module.exit_json(changed=True, response=response)


if __name__ == "__main__":
    main()
