# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_server_profile_info
short_description: Gather top-level server profile information from Cisco CIMC
description:
  - Collects a practical system snapshot from the Redfish service root, manager, system, and chassis resources.
  - This is intended as the first high-signal inventory module for the collection.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Manager identifier to query.
    type: str
    default: CIMC
  system_id:
    description:
      - System identifier to query.
    type: str
    default: 1
  chassis_id:
    description:
      - Chassis identifier to query.
    type: str
    default: 1
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Collect server profile details
  cisco.cimc.cimc_server_profile_info:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
"""

RETURN = r"""
server_profile:
  description: Aggregated server profile details.
  returned: always
  type: dict
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        manager_id=dict(type="str", default="CIMC"),
        system_id=dict(type="str", default="1"),
        chassis_id=dict(type="str", default="1"),
    )
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    service_root = client.request("GET", "/redfish/v1")
    manager = client.request("GET", "/redfish/v1/Managers/{0}".format(module.params["manager_id"]))
    system = client.request("GET", "/redfish/v1/Systems/{0}".format(module.params["system_id"]))
    chassis = client.request("GET", "/redfish/v1/Chassis/{0}".format(module.params["chassis_id"]))

    module.exit_json(
        changed=False,
        server_profile=dict(
            service_root=service_root.get("json"),
            manager=manager.get("json"),
            system=system.get("json"),
            chassis=chassis.get("json"),
            summary=_build_summary(system.get("json") or {}, manager.get("json") or {}, chassis.get("json") or {}),
        ),
    )


def _build_summary(system, manager, chassis):
    oem = system.get("Oem", {}).get("Cisco", {})
    return dict(
        system_name=system.get("Name"),
        power_state=system.get("PowerState"),
        bios_post_complete=oem.get("BiosPostComplete"),
        bmc_boot_completed=oem.get("BmcBootCompleted"),
        bmc_inventory_ready=oem.get("BmcInventoryReady"),
        manager_firmware=manager.get("FirmwareVersion"),
        chassis_model=chassis.get("Model"),
        serial_number=system.get("SerialNumber") or chassis.get("SerialNumber"),
    )


if __name__ == "__main__":
    main()
