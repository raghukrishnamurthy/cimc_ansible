# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_event_subscription_info
short_description: Gather EventService subscription data from Cisco CIMC
description:
  - Lists EventService subscriptions and optionally filters them.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  protocol:
    description:
      - Optional protocol filter.
    type: str
  destination:
    description:
      - Optional destination filter.
    type: str
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        protocol=dict(type="str"),
        destination=dict(type="str"),
    )
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    _, members = client.collection_members("/redfish/v1/EventService/Subscriptions")
    if module.params.get("protocol"):
        members = [m for m in members if m.get("Protocol") == module.params["protocol"]]
    if module.params.get("destination"):
        members = [m for m in members if m.get("Destination") == module.params["destination"]]
    module.exit_json(changed=False, subscriptions=members)


if __name__ == "__main__":
    main()
