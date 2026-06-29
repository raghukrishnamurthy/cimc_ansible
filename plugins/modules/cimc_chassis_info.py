# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_chassis_info
short_description: Gather chassis inventory from Cisco CIMC
description:
  - Retrieves the Redfish chassis resource and optionally expands assembly, power,
    thermal, sensors, and network adapter links when available.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  chassis_id:
    description:
      - Redfish chassis identifier.
    type: str
    default: '1'
  expand:
    description:
      - Expand common related chassis links when present.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(chassis_id=dict(type="str", default="1"), expand=dict(type="bool", default=True))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    chassis_id = module.params["chassis_id"]

    chassis = client.get_json("/redfish/v1/Chassis/{0}".format(chassis_id)) or {}
    result = dict(changed=False, chassis=chassis)

    if module.params["expand"]:
        result["assembly"] = _expand_single_link(client, chassis.get("Assembly"))
        result["power"] = _optional_path(client, [
            "/redfish/v1/Chassis/{0}/Power".format(chassis_id),
            "/redfish/v1/Chassis/{0}/PowerSubsystem".format(chassis_id),
        ])
        result["thermal"] = _optional_path(client, ["/redfish/v1/Chassis/{0}/Thermal".format(chassis_id)])
        result["sensors"] = _expand_collection_path(client, "/redfish/v1/Chassis/{0}/Sensors".format(chassis_id))
        result["network_adapters"] = _expand_single_link_collection(client, chassis.get("NetworkAdapters"))
        result["summary"] = dict(
            model=chassis.get("Model"),
            serial_number=chassis.get("SerialNumber"),
            health=(chassis.get("Status") or {}).get("Health"),
        )

    module.exit_json(**result)


def _expand_single_link(client, link_obj):
    path = link_obj.get("@odata.id") if isinstance(link_obj, dict) else None
    return client.get_json_optional(path) if path else None


def _expand_single_link_collection(client, link_obj):
    path = link_obj.get("@odata.id") if isinstance(link_obj, dict) else None
    if not path:
        return []
    _, members = client.collection_members_optional(path)
    return members


def _expand_collection_path(client, path):
    _, members = client.collection_members_optional(path)
    return members


def _optional_path(client, paths):
    body, _ = client.first_existing_json(paths)
    return body


if __name__ == "__main__":
    main()
