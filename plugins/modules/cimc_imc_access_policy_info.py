# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_imc_access_policy_info
short_description: Gather manager access policy information from Cisco CIMC
description:
  - Returns the ManagerNetworkProtocol resource for a CIMC manager.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Manager identifier.
    type: str
    default: CIMC
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(manager_id=dict(type="str", default="CIMC"))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    path = "/redfish/v1/Managers/{0}/NetworkProtocol".format(module.params["manager_id"])
    module.exit_json(changed=False, policy=client.get_json(path))


if __name__ == "__main__":
    main()
