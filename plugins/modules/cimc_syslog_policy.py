# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_syslog_policy
short_description: Manage a syslog event destination on Cisco CIMC
description:
  - Manages a syslog-backed EventService subscription.
  - This is a thin policy wrapper over the EventDestination Redfish resource model.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  state:
    description:
      - Desired policy state.
    type: str
    choices: [present, absent]
    default: present
  destination:
    description:
      - Syslog destination host or URI.
    type: str
    required: true
  port:
    description:
      - Syslog destination port.
    type: int
    default: 514
  context:
    description:
      - Optional syslog context.
    type: str
  syslog_filters:
    description:
      - Optional CIMC syslog filter list.
    type: list
    elements: str
  payload:
    description:
      - Additional raw subscription attributes.
    type: dict
  test_connection:
    description:
      - Invoke the Cisco OEM remote syslog test action after ensuring the policy is present.
    type: bool
    default: false
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Configure a syslog destination
  cisco.cimc.cimc_syslog_policy:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    destination: 10.10.10.50
    port: 514
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, is_subset_equal, merge_desired, strip_none


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        state=dict(type="str", choices=["present", "absent"], default="present"),
        destination=dict(type="str", required=True),
        port=dict(type="int", default=514),
        context=dict(type="str"),
        syslog_filters=dict(type="list", elements="str"),
        payload=dict(type="dict"),
        test_connection=dict(type="bool", default=False),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    subscription = find_syslog_subscription(client, module.params["destination"])

    if module.params["state"] == "absent":
        if not subscription:
            module.exit_json(changed=False)
        if module.check_mode:
            module.exit_json(changed=True, subscription=subscription)
        response = client.request("DELETE", subscription["@odata.id"])
        module.exit_json(changed=True, response=response)

    desired = {
        "Destination": module.params["destination"],
        "Protocol": "Syslog",
        "Context": module.params.get("context"),
        "Port": module.params["port"],
    }
    if module.params.get("syslog_filters") is not None:
        desired["SyslogFilters"] = module.params["syslog_filters"]
    if module.params.get("payload"):
        desired = merge_desired(desired, module.params["payload"])
    desired = strip_none(desired)

    if not subscription:
        if module.check_mode:
            module.exit_json(changed=True, desired=desired)
        response = client.request("POST", "/redfish/v1/EventService/Subscriptions", payload=desired)
        result = dict(changed=True, response=response)
        created = _find_subscription_from_response(client, response) or find_syslog_subscription(client, module.params["destination"])
        if module.params["test_connection"]:
            result["syslog_test"] = run_syslog_test(client, created)
        module.exit_json(**result)

    patch_payload = {}
    for key, value in desired.items():
        if not is_subset_equal(value, subscription.get(key)):
            patch_payload[key] = value

    if not patch_payload:
        module.exit_json(changed=False, subscription=subscription)

    if module.check_mode:
        module.exit_json(changed=True, desired=patch_payload, subscription=subscription)

    response = client.request("PATCH", subscription["@odata.id"], payload=patch_payload)
    updated = client.get_json(subscription["@odata.id"]) or {}
    result = dict(changed=True, response=response, subscription=updated)
    if module.params["test_connection"]:
        result["syslog_test"] = run_syslog_test(client, updated)
    module.exit_json(**result)


def find_syslog_subscription(client, destination):
    _, members = client.collection_members("/redfish/v1/EventService/Subscriptions")
    for member in members:
        if member.get("Protocol") == "Syslog" and member.get("Destination") == destination:
            return member
    return None


def _find_subscription_from_response(client, response):
    location = (response.get("headers") or {}).get("Location") or (response.get("headers") or {}).get("location")
    if location:
        return client.get_json_optional(location)
    return None


def run_syslog_test(client, subscription):
    if not isinstance(subscription, dict):
        return None
    target = (((subscription.get("Actions") or {}).get("Oem") or {}).get("#CiscoUCSExtensions.TestRemoteSyslogCfg") or {}).get("target")
    if not target:
        return None
    return client.request_optional("POST", target, payload={}, allowed_statuses=[404, 405, 409])


if __name__ == "__main__":
    main()
