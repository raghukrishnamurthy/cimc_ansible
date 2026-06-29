# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_internal_storage_policy_info
short_description: Gather Cisco internal storage information from CIMC
description:
  - Returns Cisco internal storage collection or a specific member.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Manager identifier.
    type: str
    default: CIMC
  storage_id:
    description:
      - Optional internal storage identifier.
    type: str
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(manager_id=dict(type="str", default="CIMC"), storage_id=dict(type="str"))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    base = "/redfish/v1/Managers/{0}/Oem/CiscoInternalStorage".format(module.params["manager_id"])
    if module.params.get("storage_id"):
        module.exit_json(changed=False, internal_storage=client.get_json(base + "/" + module.params["storage_id"]))
    collection = client.get_json(base) or {}
    members = collection.get("Members", [])
    expanded = [client.get_json(item["@odata.id"]) for item in members if isinstance(item, dict) and item.get("@odata.id")]
    module.exit_json(changed=False, collection=collection, internal_storage=expanded)


if __name__ == "__main__":
    main()
