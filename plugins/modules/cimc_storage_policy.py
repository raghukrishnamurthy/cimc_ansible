# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_storage_policy
short_description: Manage storage volumes on Cisco CIMC
description:
  - Creates, updates, or deletes storage volumes beneath a selected storage controller.
  - Uses a generic payload model so controller-specific OEM shapes can still be expressed.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  state:
    description:
      - Desired volume state.
    type: str
    choices: [present, absent]
    default: present
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
  controller_id:
    description:
      - Storage controller identifier.
    type: str
    required: true
  volume_id:
    description:
      - Existing volume identifier for update or delete.
    type: str
  payload:
    description:
      - Volume payload for create or update.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, is_subset_equal, validate_storage_payload


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        state=dict(type="str", choices=["present", "absent"], default="present"),
        system_id=dict(type="str", default="1"),
        controller_id=dict(type="str", required=True),
        volume_id=dict(type="str"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)
    volumes_path = "/redfish/v1/Systems/{0}/Storage/{1}/Volumes".format(module.params["system_id"], module.params["controller_id"])

    volume = None
    if module.params.get("volume_id"):
        volume = client.get_json(volumes_path + "/" + module.params["volume_id"])

    if module.params["state"] == "absent":
        if not volume:
            module.exit_json(changed=False)
        if module.check_mode:
            module.exit_json(changed=True, volume=volume)
        response = client.request("DELETE", volumes_path + "/" + module.params["volume_id"])
        module.exit_json(changed=True, response=response)

    if not module.params.get("payload"):
        module.fail_json(msg="payload is required when state=present")
    validate_storage_payload(module, module.params["payload"])

    if not volume:
        if module.check_mode:
            module.exit_json(changed=True, desired=module.params["payload"])
        response = client.request("POST", volumes_path, payload=module.params["payload"])
        module.exit_json(changed=True, response=response)

    if is_subset_equal(module.params["payload"], volume):
        module.exit_json(changed=False, volume=volume)

    if module.check_mode:
        module.exit_json(changed=True, volume=volume, desired=module.params["payload"])

    response = client.request("PATCH", volumes_path + "/" + module.params["volume_id"], payload=module.params["payload"])
    updated = client.get_json(volumes_path + "/" + module.params["volume_id"])
    module.exit_json(changed=True, response=response, volume=updated)


if __name__ == "__main__":
    main()
