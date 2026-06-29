# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_drive_action
short_description: Run drive-level Redfish or OEM actions on Cisco CIMC
description:
  - Wraps drive actions under a selected storage controller.
  - Uses a raw payload model because supported actions vary across controller and media types.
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
  drive_id:
    description:
      - Drive identifier.
    type: str
    required: true
  action_path:
    description:
      - Action suffix to invoke below the drive resource, such as C(Actions/Drive.SecureErase) or C(Actions/Oem/CiscoUCSExtensions.SomeAction).
    type: str
    required: true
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
        system_id=dict(type="str", default="1"),
        controller_id=dict(type="str", required=True),
        drive_id=dict(type="str", required=True),
        action_path=dict(type="str", required=True),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)
    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True)
    path = "/redfish/v1/Systems/{0}/Storage/{1}/Drives/{2}/{3}".format(
        module.params["system_id"],
        module.params["controller_id"],
        module.params["drive_id"],
        module.params["action_path"].lstrip("/"),
    )
    response = client.request("POST", path, payload=module.params.get("payload") or {})
    module.exit_json(changed=True, response=response)


if __name__ == "__main__":
    main()
