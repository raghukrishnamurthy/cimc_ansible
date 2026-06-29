# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_firmware_activation
short_description: Control pending firmware start-image behavior on Cisco CIMC
description:
  - Wraps the Cisco OEM C(SetStartImageVersion) action on UpdateService.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  image_version:
    description:
      - Start image version to activate or select.
    type: str
    required: true
  payload:
    description:
      - Extra raw fields to merge into the request body.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        image_version=dict(type="str", required=True),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True)

    payload = {"ImageVersion": module.params["image_version"]}
    if module.params.get("payload"):
        payload.update(module.params["payload"])

    response = client.request(
        "POST",
        "/redfish/v1/UpdateService/Actions/Oem/CiscoUpdateService.SetStartImageVersion",
        payload=payload,
    )
    module.exit_json(changed=True, response=response)


if __name__ == "__main__":
    main()
