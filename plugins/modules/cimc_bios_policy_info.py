# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_bios_policy_info
short_description: Gather BIOS settings from Cisco CIMC
description:
  - Returns the BIOS resource for the target system.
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
    path = "/redfish/v1/Systems/{0}/Bios".format(module.params["system_id"])
    module.exit_json(changed=False, bios=client.get_json(path))


if __name__ == "__main__":
    main()
