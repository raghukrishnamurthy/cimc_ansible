# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_bios_policy
short_description: Configure BIOS settings on Cisco CIMC
description:
  - Patches BIOS attributes through the Redfish BIOS resource.
  - Optionally resets BIOS settings to defaults through the C(Bios.ResetBios) action.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
  attributes:
    description:
      - BIOS attribute map to apply.
      - CIMC expects BIOS token values as strings.
    type: dict
  reset_to_defaults:
    description:
      - Reset BIOS settings to defaults before or instead of patching attributes.
    type: bool
    default: false
  reset_cmos:
    description:
      - Invoke the Cisco OEM BIOS CMOS reset action.
    type: bool
    default: false
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, is_subset_equal, validate_bios_attributes


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        system_id=dict(type="str", default="1"),
        attributes=dict(type="dict"),
        reset_to_defaults=dict(type="bool", default=False),
        reset_cmos=dict(type="bool", default=False),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    bios_path = "/redfish/v1/Systems/{0}/Bios".format(module.params["system_id"])
    current = client.get_json(bios_path) or {}

    changed = False
    responses = []
    desired = {}
    if module.params.get("attributes") is not None:
        validate_bios_attributes(module, module.params["attributes"])
        desired = {"Attributes": module.params["attributes"]}

    if module.check_mode:
        will_change = module.params["reset_to_defaults"] or module.params["reset_cmos"] or (desired and not is_subset_equal(desired, current))
        module.exit_json(changed=will_change, bios=current, desired=desired)

    if module.params["reset_to_defaults"]:
        reset_response = client.request("POST", bios_path + "/Actions/Bios.ResetBios", payload={})
        responses.append(reset_response)
        changed = True

    if module.params["reset_cmos"]:
        cmos_response = client.request(
            "POST",
            "/redfish/v1/Systems/{0}/Actions/Oem/ComputerSystem.ResetBIOSCMOS".format(module.params["system_id"]),
            payload={},
        )
        responses.append(cmos_response)
        changed = True

    if desired and not is_subset_equal(desired, current):
        patch_result = client.patch_if_needed(bios_path, desired, current=current)
        if patch_result["changed"]:
            changed = True
            responses.append(patch_result["response"])

    updated = client.get_json(bios_path) if changed else current
    module.exit_json(changed=changed, bios=updated, desired=desired, responses=responses)


if __name__ == "__main__":
    main()
