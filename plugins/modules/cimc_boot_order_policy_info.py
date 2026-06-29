# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_boot_order_policy_info
short_description: Gather boot policy information from Cisco CIMC
description:
  - Returns the Boot object from the ComputerSystem resource.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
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
    path = "/redfish/v1/Systems/{0}".format(module.params["system_id"])
    body = client.get_json(path) or {}
    module.exit_json(changed=False, boot=body.get("Boot"), system=body)


if __name__ == "__main__":
    main()
