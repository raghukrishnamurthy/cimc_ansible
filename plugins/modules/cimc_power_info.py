# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_power_info
short_description: Gather chassis power inventory and controls from Cisco CIMC
description:
  - Retrieves chassis power-related Redfish resources, preferring standard power resources
    and falling back to power control resources when needed.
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

    power, power_path = client.first_existing_json([
        "/redfish/v1/Chassis/{0}/Power".format(chassis_id),
        "/redfish/v1/Chassis/{0}/PowerSubsystem".format(chassis_id),
    ])
    controls, controls_path = client.first_existing_json([
        "/redfish/v1/Chassis/{0}/Controls/PowerLimit".format(chassis_id),
        "/redfish/v1/Chassis/{0}/Controls".format(chassis_id),
    ])

    module.exit_json(
        changed=False,
        power=power,
        power_path=power_path,
        controls=controls,
        controls_path=controls_path,
        summary=dict(
            health=(power.get("Status") or {}).get("Health") if isinstance(power, dict) else None,
            state=(power.get("Status") or {}).get("State") if isinstance(power, dict) else None,
        ),
    )


if __name__ == "__main__":
    main()
