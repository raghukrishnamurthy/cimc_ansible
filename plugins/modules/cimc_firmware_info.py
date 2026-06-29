# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_firmware_info
short_description: Gather firmware and software inventory from Cisco CIMC
description:
  - Queries Redfish update service inventory resources for Cisco CIMC.
  - Returns both firmware inventory and software inventory collections when available.
extends_documentation_fragment:
  - cisco.cimc.cimc
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Collect firmware inventory
  cisco.cimc.cimc_firmware_info:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
"""

RETURN = r"""
firmware_inventory:
  description: Firmware inventory collection.
  returned: always
  type: dict
software_inventory:
  description: Software inventory collection.
  returned: always
  type: dict
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    module = AnsibleModule(argument_spec=get_common_argument_spec())
    client = RedfishClient(module)

    update_service = client.request("GET", "/redfish/v1/UpdateService")
    firmware_inventory = client.request("GET", "/redfish/v1/UpdateService/FirmwareInventory")
    software_inventory = client.request("GET", "/redfish/v1/UpdateService/SoftwareInventory")

    module.exit_json(
        changed=False,
        update_service=update_service.get("json"),
        firmware_inventory=firmware_inventory.get("json"),
        software_inventory=software_inventory.get("json"),
    )


if __name__ == "__main__":
    main()
