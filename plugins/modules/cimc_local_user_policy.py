# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_local_user_policy
short_description: Manage a local CIMC Redfish user account
description:
  - Creates, updates, or deletes a local user account under AccountService.
  - The module is intentionally scoped to a single user per task to keep behavior explicit and predictable.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  state:
    description:
      - Desired user state.
    type: str
    choices: [present, absent]
    default: present
  username:
    description:
      - Username to manage.
    type: str
    required: true
  password:
    description:
      - Password for the user.
      - Required when creating a user.
    type: str
    no_log: true
  role:
    description:
      - Role identifier for the account.
    type: str
    default: ReadOnly
  enabled:
    description:
      - Whether the account is enabled.
    type: bool
    default: true
  account_types:
    description:
      - Account types to request, such as C(Redfish) or C(SNMP).
    type: list
    elements: str
    default: [Redfish]
  snmp:
    description:
      - Optional SNMP object when creating or updating SNMP-backed users.
    type: dict
  oem_account_types:
    description:
      - Optional Cisco OEM account types such as C(KVMOneTime).
    type: list
    elements: str
  always_update_password:
    description:
      - Update the password on every run when a password is supplied.
    type: bool
    default: false
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Create a readonly user
  cisco.cimc.cimc_local_user_policy:
    baseuri: "{{ cimc_host }}"
    username: ops-reader
    password: "{{ vault_ops_reader_password }}"
    role: ReadOnly
    enabled: true
    account_types:
      - Redfish
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, is_subset_equal, strip_none


ROLE_ALIASES = {
    "admin": "Administrator",
    "administrator": "Administrator",
    "readonly": "ReadOnly",
    "read-only": "ReadOnly",
    "read_only": "ReadOnly",
    "user": "Operator",
    "operator": "Operator",
    "snmponly": "SNMPOnly",
}


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        state=dict(type="str", choices=["present", "absent"], default="present"),
        username=dict(type="str", required=True),
        password=dict(type="str", no_log=True),
        role=dict(type="str", default="ReadOnly"),
        enabled=dict(type="bool", default=True),
        account_types=dict(type="list", elements="str", default=["Redfish"]),
        snmp=dict(type="dict"),
        oem_account_types=dict(type="list", elements="str"),
        always_update_password=dict(type="bool", default=False),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    account = find_account(client, module.params["username"])

    if module.params["state"] == "absent":
        if not account:
            module.exit_json(changed=False)
        if module.check_mode:
            module.exit_json(changed=True, account=account)
        response = client.request("DELETE", account["@odata.id"])
        module.exit_json(changed=True, response=response)

    desired = build_account_payload(module)

    if not account:
        if not module.params.get("password"):
            module.fail_json(msg="password is required when creating a new user")
        if module.check_mode:
            module.exit_json(changed=True, desired=desired)
        response = client.request("POST", "/redfish/v1/AccountService/Accounts", payload=desired)
        module.exit_json(changed=True, response=response)

    patch_payload = build_patch_payload(module, desired, account)
    if not patch_payload:
        module.exit_json(changed=False, account=account)

    if module.check_mode:
        module.exit_json(changed=True, account=account, desired=patch_payload)

    response = client.request("PATCH", account["@odata.id"], payload=patch_payload)
    updated = client.get_json(account["@odata.id"]) or {}
    module.exit_json(changed=True, response=response, account=updated)


def normalize_role(role):
    if role is None:
        return None
    key = role.replace(" ", "").replace("_", "").replace("-", "").lower()
    return ROLE_ALIASES.get(key, role)


def build_account_payload(module):
    payload = {
        "UserName": module.params["username"],
        "RoleId": normalize_role(module.params["role"]),
        "Enabled": module.params["enabled"],
        "AccountTypes": module.params["account_types"],
    }
    if module.params.get("password"):
        payload["Password"] = module.params["password"]
    if module.params.get("snmp") is not None:
        payload["SNMP"] = module.params["snmp"]
    if module.params.get("oem_account_types") is not None:
        payload.setdefault("Oem", {}).setdefault("Cisco", {})["OEMAccountTypes"] = module.params["oem_account_types"]
    return strip_none(payload)


def build_patch_payload(module, desired, current):
    patch = {}
    for key in ("RoleId", "Enabled", "AccountTypes", "SNMP", "Oem"):
        if key in desired and not is_subset_equal(desired[key], current.get(key)):
            patch[key] = desired[key]
    if module.params.get("password") and module.params["always_update_password"]:
        patch["Password"] = module.params["password"]
    return strip_none(patch)


def find_account(client, username):
    _, members = client.collection_members("/redfish/v1/AccountService/Accounts")
    for member in members:
        if member.get("UserName") == username or member.get("Id") == username:
            return member
    return None


if __name__ == "__main__":
    main()
