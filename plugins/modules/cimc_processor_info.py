# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_processor_info
short_description: Gather processor inventory from Cisco CIMC
description:
  - Enumerates Redfish processor resources for a CIMC system and provides a compact health summary.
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
    path = "/redfish/v1/Systems/{0}/Processors".format(module.params["system_id"])
    collection, processors = client.collection_members_optional(path)

    module.exit_json(
        changed=False,
        collection=collection,
        processors=processors,
        summary=dict(
            processor_count=len(processors),
            health_values=sorted({(item.get("Status") or {}).get("Health") for item in processors if (item.get("Status") or {}).get("Health")}),
        ),
    )


if __name__ == "__main__":
    main()
