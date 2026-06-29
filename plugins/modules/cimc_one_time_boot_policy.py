# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_one_time_boot_policy
short_description: Configure one-time boot on Cisco CIMC
description:
  - Convenience wrapper around boot override settings for one-time boot workflows.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
  target:
    description:
      - One-time boot target.
    type: str
    required: true
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        system_id=dict(type="str", default="1"),
        target=dict(type="str", required=True),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)
    path = "/redfish/v1/Systems/{0}".format(module.params["system_id"])
    desired = {
        "Boot": {
            "BootSourceOverrideTarget": module.params["target"],
            "BootSourceOverrideEnabled": "Once",
        }
    }
    current = client.get_json(path) or {}
    if module.check_mode:
        from ansible_collections.cisco.cimc.plugins.module_utils.cimc import is_subset_equal
        module.exit_json(changed=not is_subset_equal(desired, current), desired=desired)
    result = client.patch_if_needed(path, desired, current=current)
    updated = client.get_json(path) if result["changed"] else current
    module.exit_json(changed=result["changed"], boot=updated.get("Boot"), response=result.get("response"))


if __name__ == "__main__":
    main()
