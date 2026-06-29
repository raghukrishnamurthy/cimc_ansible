# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_manager_info
short_description: Gather manager inventory and status from Cisco CIMC
description:
  - Retrieves the CIMC manager resource and optionally expands Ethernet interfaces and log services.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Redfish manager identifier.
    type: str
    default: CIMC
  expand:
    description:
      - Expand related Ethernet interfaces and log services when present.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(manager_id=dict(type="str", default="CIMC"), expand=dict(type="bool", default=True))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    manager_id = module.params["manager_id"]

    manager = client.get_json("/redfish/v1/Managers/{0}".format(manager_id)) or {}
    result = dict(changed=False, manager=manager)

    if module.params["expand"]:
        result["ethernet_interfaces"] = _expand_link_collection(client, manager.get("EthernetInterfaces"))
        result["log_services"] = _expand_link_collection(client, manager.get("LogServices"))
        result["summary"] = dict(
            firmware_version=manager.get("FirmwareVersion"),
            health=(manager.get("Status") or {}).get("Health"),
            service_entry_point_uuid=manager.get("UUID"),
        )

    module.exit_json(**result)


def _expand_link_collection(client, link_obj):
    path = link_obj.get("@odata.id") if isinstance(link_obj, dict) else None
    if not path:
        return []
    _, members = client.collection_members_optional(path)
    return members


if __name__ == "__main__":
    main()
