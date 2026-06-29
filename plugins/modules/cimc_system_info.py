# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_system_info
short_description: Gather Redfish system inventory from Cisco CIMC
description:
  - Retrieves a Cisco CIMC C(ComputerSystem) resource and optionally expands
    related subresources that are useful for inventory and readiness checks.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: '1'
  expand:
    description:
      - Expand BIOS, boot, processor summary, and memory summary related links when present.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(system_id=dict(type="str", default="1"), expand=dict(type="bool", default=True))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    system_id = module.params["system_id"]

    system = client.get_json("/redfish/v1/Systems/{0}".format(system_id)) or {}
    result = dict(changed=False, system=system)

    if module.params["expand"]:
        bios_link = system.get("Bios", {}).get("@odata.id") if isinstance(system.get("Bios"), dict) else None
        if bios_link:
            result["bios"] = client.get_json_optional(bios_link)
        if isinstance(system.get("Boot"), dict):
            result["boot"] = system.get("Boot")
        result["summary"] = _build_summary(system)

    module.exit_json(**result)


def _build_summary(system):
    status = system.get("Status", {}) if isinstance(system.get("Status"), dict) else {}
    oem = system.get("Oem", {}).get("Cisco", {}) if isinstance(system.get("Oem"), dict) else {}
    return dict(
        name=system.get("Name"),
        power_state=system.get("PowerState"),
        health=status.get("Health"),
        health_rollup=status.get("HealthRollup"),
        bios_post_complete=oem.get("BiosPostComplete"),
        bmc_boot_completed=oem.get("BmcBootCompleted"),
        bmc_inventory_ready=oem.get("BmcInventoryReady"),
        processor_count=(system.get("ProcessorSummary") or {}).get("Count"),
        memory_gib=(system.get("MemorySummary") or {}).get("TotalSystemMemoryGiB"),
    )


if __name__ == "__main__":
    main()
