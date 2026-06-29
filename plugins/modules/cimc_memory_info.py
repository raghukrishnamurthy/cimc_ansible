# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_memory_info
short_description: Gather memory inventory from Cisco CIMC
description:
  - Enumerates Redfish memory resources for a CIMC system.
  - Also returns memory domain and chunk resources when the implementation exposes them.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: '1'
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(system_id=dict(type="str", default="1"))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    system_id = module.params["system_id"]

    memory_collection, memory = client.collection_members_optional("/redfish/v1/Systems/{0}/Memory".format(system_id))
    memory_domain, memory_domain_path = client.first_existing_json([
        "/redfish/v1/Systems/{0}/MemoryDomains".format(system_id),
        "/redfish/v1/Systems/{0}/MemoryDomain".format(system_id),
    ])
    memory_chunks, memory_chunks_path = client.first_existing_json([
        "/redfish/v1/Systems/{0}/MemoryChunks".format(system_id),
    ])

    module.exit_json(
        changed=False,
        collection=memory_collection,
        memory=memory,
        memory_domain=memory_domain,
        memory_domain_path=memory_domain_path,
        memory_chunks=memory_chunks,
        memory_chunks_path=memory_chunks_path,
        summary=dict(
            dimm_count=len(memory),
            health_values=sorted({(item.get("Status") or {}).get("Health") for item in memory if (item.get("Status") or {}).get("Health")}),
            capacity_mib=sum(item.get("CapacityMiB", 0) for item in memory if isinstance(item.get("CapacityMiB"), int)),
        ),
    )


if __name__ == "__main__":
    main()
