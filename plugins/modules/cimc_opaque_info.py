# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_opaque_info
short_description: Gather Cisco CIMC opaque OEM mapping data
description:
  - Retrieves the Cisco opaque OEM resource used by QALI for BIOS token, boot order,
    and one-time boot translation or hashing checks.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  item_url_contains:
    description:
      - Optional substring filter against opaque item C(URL) values.
    type: str
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(item_url_contains=dict(type="str"))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    opaque = client.get_json_optional("/redfish/v1/Oem/CiscoOpaque") or {}
    items = opaque.get("OpaqueItems", []) if isinstance(opaque, dict) else []
    if module.params.get("item_url_contains"):
        token = module.params["item_url_contains"]
        items = [item for item in items if token in (item.get("URL") or "")]

    module.exit_json(
        changed=False,
        opaque=opaque,
        opaque_items=items,
        summary=dict(
            opaque_item_count=len(items),
            urls=[item.get("URL") for item in items if item.get("URL")],
        ),
    )


if __name__ == "__main__":
    main()
