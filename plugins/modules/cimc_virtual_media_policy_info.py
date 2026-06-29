# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_virtual_media_policy_info
short_description: Gather virtual media information from Cisco CIMC
description:
  - Lists virtual media devices for a CIMC manager.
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
    collection, members = client.collection_members("/redfish/v1/Managers/{0}/VirtualMedia".format(module.params["manager_id"]))
    module.exit_json(changed=False, collection=collection, virtual_media=members)


if __name__ == "__main__":
    main()
