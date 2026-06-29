# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_sensor_info
short_description: Gather sensor inventory and health from Cisco CIMC
description:
  - Enumerates the Redfish sensor collection for a chassis and returns sensor health details.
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
    path = "/redfish/v1/Chassis/{0}/Sensors".format(module.params["chassis_id"])
    collection, sensors = client.collection_members_optional(path)

    module.exit_json(
        changed=False,
        collection=collection,
        sensors=sensors,
        summary=dict(
            sensor_count=len(sensors),
            health_values=sorted({(item.get("Status") or {}).get("Health") for item in sensors if (item.get("Status") or {}).get("Health")}),
            critical_sensor_count=sum(1 for item in sensors if (item.get("Status") or {}).get("Health") not in (None, "OK", "Warning")),
        ),
    )


if __name__ == "__main__":
    main()
