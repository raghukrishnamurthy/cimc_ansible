# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_event_service_info
short_description: Gather event service and alert subscription state from Cisco CIMC
description:
  - Retrieves the Redfish event service resource and expands subscriptions when present.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  expand_subscriptions:
    description:
      - Expand the current event subscription collection when available.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(expand_subscriptions=dict(type="bool", default=True))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    event_service = client.get_json_optional("/redfish/v1/EventService") or {}
    subscriptions = []
    if module.params["expand_subscriptions"]:
        link = event_service.get("Subscriptions", {}).get("@odata.id") if isinstance(event_service.get("Subscriptions"), dict) else None
        if link:
            _, subscriptions = client.collection_members_optional(link)

    module.exit_json(
        changed=False,
        event_service=event_service,
        subscriptions=subscriptions,
        summary=dict(
            status_health=(event_service.get("Status") or {}).get("Health") if isinstance(event_service, dict) else None,
            subscription_count=len(subscriptions),
            service_enabled=event_service.get("ServiceEnabled") if isinstance(event_service, dict) else None,
        ),
    )


if __name__ == "__main__":
    main()
