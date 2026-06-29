# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_kvm_action
short_description: Run Cisco CIMC KVM OEM actions
description:
  - Wraps OEM KVM-related actions exposed under the CIMC manager network protocol resource.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Redfish manager identifier.
    type: str
    default: CIMC
  command:
    description:
      - KVM command to run.
    type: str
    choices: [reset]
    default: reset
  payload:
    description:
      - Optional raw action payload.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        manager_id=dict(type="str", default="CIMC"),
        command=dict(type="str", choices=["reset"], default="reset"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True)

    action = "CiscoUCSExtensions.ResetKVM"
    path = "/redfish/v1/Managers/{0}/NetworkProtocol/Actions/Oem/{1}".format(module.params["manager_id"], action)
    response = client.request("POST", path, payload=module.params.get("payload") or {})
    module.exit_json(changed=True, response=response, command=module.params["command"])


if __name__ == "__main__":
    main()
