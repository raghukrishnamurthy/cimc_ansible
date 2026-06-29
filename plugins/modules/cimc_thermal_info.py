# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_thermal_info
short_description: Gather chassis thermal inventory from Cisco CIMC
description:
  - Retrieves the chassis thermal resource and returns the commonly used fan and temperature sections.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  chassis_id:
    description:
      - Redfish chassis identifier.
    type: str
    default: '1'
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(chassis_id=dict(type="str", default="1"))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    chassis_id = module.params["chassis_id"]

    thermal = client.get_json_optional("/redfish/v1/Chassis/{0}/Thermal".format(chassis_id)) or {}
    module.exit_json(
        changed=False,
        thermal=thermal,
        fans=thermal.get("Fans", []) if isinstance(thermal, dict) else [],
        temperatures=thermal.get("Temperatures", []) if isinstance(thermal, dict) else [],
        summary=dict(
            fan_count=len(thermal.get("Fans", [])) if isinstance(thermal, dict) else 0,
            temperature_count=len(thermal.get("Temperatures", [])) if isinstance(thermal, dict) else 0,
        ),
    )


if __name__ == "__main__":
    main()
