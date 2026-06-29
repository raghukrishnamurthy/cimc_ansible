# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_snmp_policy_info
short_description: Gather SNMP policy information from Cisco CIMC
description:
  - Returns the SNMP section and related OEM fields from ManagerNetworkProtocol.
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
    body = client.get_json(path) or {}
    module.exit_json(
        changed=False,
        snmp=body.get("SNMP"),
        oem_cisco=(body.get("Oem") or {}).get("Cisco"),
        policy=body,
    )


if __name__ == "__main__":
    main()
