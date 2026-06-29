# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_boot_order_policy
short_description: Configure boot override settings on Cisco CIMC
description:
  - Updates the C(Boot) object on the ComputerSystem resource.
  - This covers override target and enablement, which is the Redfish-visible boot policy surface exposed by CIMC.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
  boot_source_override_target:
    description:
      - Boot source override target.
    type: str
  boot_source_override_enabled:
    description:
      - Boot override enablement value, such as C(Disabled), C(Once), or C(Continuous).
    type: str
  payload:
    description:
      - Extra Boot fields to merge into the request.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, is_subset_equal, merge_desired, strip_none


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        system_id=dict(type="str", default="1"),
        boot_source_override_target=dict(type="str"),
        boot_source_override_enabled=dict(type="str"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    path = "/redfish/v1/Systems/{0}".format(module.params["system_id"])
    current = client.get_json(path) or {}
    desired = {"Boot": {}}
    if module.params.get("boot_source_override_target") is not None:
        desired["Boot"]["BootSourceOverrideTarget"] = module.params["boot_source_override_target"]
    if module.params.get("boot_source_override_enabled") is not None:
        desired["Boot"]["BootSourceOverrideEnabled"] = module.params["boot_source_override_enabled"]
    if module.params.get("payload"):
        desired["Boot"] = merge_desired(desired["Boot"], module.params["payload"])
    desired = strip_none(desired)

    if module.check_mode:
        module.exit_json(changed=not is_subset_equal(desired, current), boot=current.get("Boot"), desired=desired.get("Boot"))

    result = client.patch_if_needed(path, desired, current=current)
    updated = client.get_json(path) if result["changed"] else current
    module.exit_json(changed=result["changed"], boot=updated.get("Boot"), desired=desired.get("Boot"), response=result.get("response"))


if __name__ == "__main__":
    main()
