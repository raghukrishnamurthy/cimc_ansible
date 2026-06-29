# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_local_user_policy_info
short_description: Gather local user information from Cisco CIMC
description:
  - Lists local account objects from AccountService.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  username:
    description:
      - Optional username filter.
    type: str
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(username=dict(type="str"))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    _, members = client.collection_members("/redfish/v1/AccountService/Accounts")
    if module.params.get("username"):
        members = [m for m in members if m.get("UserName") == module.params["username"] or m.get("Id") == module.params["username"]]
    module.exit_json(changed=False, users=members)


if __name__ == "__main__":
    main()
