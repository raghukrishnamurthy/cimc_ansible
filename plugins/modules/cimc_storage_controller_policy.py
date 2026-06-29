# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_storage_controller_policy
short_description: Run storage controller actions on Cisco CIMC
description:
  - Wraps storage controller-level Redfish or OEM actions.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
  controller_id:
    description:
      - Storage controller identifier.
    type: str
    required: true
  command:
    description:
      - Controller command to run.
    type: str
    choices: [reset]
    default: reset
  payload:
    description:
      - Extra payload fields.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        system_id=dict(type="str", default="1"),
        controller_id=dict(type="str", required=True),
        command=dict(type="str", choices=["reset"], default="reset"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)
    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True)
    path = "/redfish/v1/Systems/{0}/Storage/{1}/Actions/Oem/CiscoUCSExtensions.StorageControllerReset".format(
        module.params["system_id"], module.params["controller_id"]
    )
    response = client.request("POST", path, payload=module.params.get("payload") or {})
    module.exit_json(changed=True, response=response)


if __name__ == "__main__":
    main()
