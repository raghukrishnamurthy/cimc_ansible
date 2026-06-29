# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_event_subscription
short_description: Manage Redfish event subscriptions on Cisco CIMC
description:
  - Creates, updates, or deletes entries under the EventService subscription collection.
  - Supports standard Redfish alert subscriptions and Cisco-specific transports such as Syslog through the generic payload model.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  state:
    description:
      - Desired subscription state.
    type: str
    choices: [present, absent]
    default: present
  subscription_id:
    description:
      - Explicit subscription identifier to manage.
    type: str
  destination:
    description:
      - Subscription destination URI or host string.
    type: str
  protocol:
    description:
      - Protocol for the destination, such as C(Redfish), C(Syslog), or C(SNMPv2c).
    type: str
  context:
    description:
      - Optional caller context string.
    type: str
  event_types:
    description:
      - Event types for the subscription.
    type: list
    elements: str
  payload:
    description:
      - Additional raw subscription properties to merge into the request body.
    type: dict
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Create a Redfish alert subscription
  cisco.cimc.cimc_event_subscription:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    destination: https://listener.example/redfish/events
    protocol: Redfish
    context: core-alerts
    event_types:
      - Alert
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, is_subset_equal, merge_desired, strip_none


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        state=dict(type="str", choices=["present", "absent"], default="present"),
        subscription_id=dict(type="str"),
        destination=dict(type="str"),
        protocol=dict(type="str"),
        context=dict(type="str"),
        event_types=dict(type="list", elements="str"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True,
        required_if=[("state", "present", ["destination", "protocol"])],
    )
    client = RedfishClient(module)

    subscription = find_subscription(client, module.params.get("subscription_id"), module.params.get("destination"), module.params.get("protocol"))

    if module.params["state"] == "absent":
        if not subscription:
            module.exit_json(changed=False)
        if module.check_mode:
            module.exit_json(changed=True, subscription=subscription)
        response = client.request("DELETE", subscription["@odata.id"])
        module.exit_json(changed=True, response=response)

    desired = build_subscription_payload(module.params)

    if not subscription:
        if module.check_mode:
            module.exit_json(changed=True, desired=desired)
        response = client.request("POST", "/redfish/v1/EventService/Subscriptions", payload=desired)
        module.exit_json(changed=True, response=response)

    patch_payload = {}
    for key, value in desired.items():
        if not is_subset_equal(value, subscription.get(key)):
            patch_payload[key] = value
    patch_payload = strip_none(patch_payload)

    if not patch_payload:
        module.exit_json(changed=False, subscription=subscription)

    if module.check_mode:
        module.exit_json(changed=True, desired=patch_payload, subscription=subscription)

    response = client.request("PATCH", subscription["@odata.id"], payload=patch_payload)
    updated = client.get_json(subscription["@odata.id"]) or {}
    module.exit_json(changed=True, response=response, subscription=updated)


def build_subscription_payload(params):
    payload = {
        "Destination": params.get("destination"),
        "Protocol": params.get("protocol"),
        "Context": params.get("context"),
        "EventTypes": params.get("event_types"),
    }
    if params.get("payload"):
        payload = merge_desired(payload, params["payload"])
    return strip_none(payload)


def find_subscription(client, subscription_id, destination, protocol):
    _, members = client.collection_members("/redfish/v1/EventService/Subscriptions")
    for member in members:
        if subscription_id and (member.get("Id") == subscription_id or member.get("@odata.id", "").endswith("/" + subscription_id)):
            return member
        if destination and protocol and member.get("Destination") == destination and member.get("Protocol") == protocol:
            return member
    return None


if __name__ == "__main__":
    main()
