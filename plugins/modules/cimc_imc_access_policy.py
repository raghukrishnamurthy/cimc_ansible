# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_imc_access_policy
short_description: Configure manager access services on Cisco CIMC
description:
  - Configures the Redfish ManagerNetworkProtocol resource for Cisco CIMC.
  - This module is intentionally shaped like an Intersight-style policy module while writing directly to CIMC Redfish resources.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  state:
    description:
      - Desired policy state.
    type: str
    choices: [present]
    default: present
  manager_id:
    description:
      - Manager identifier.
    type: str
    default: CIMC
  http:
    description:
      - HTTP protocol settings.
    type: dict
  https:
    description:
      - HTTPS protocol settings.
    type: dict
  ssh:
    description:
      - SSH protocol settings.
    type: dict
  kvmip:
    description:
      - KVMIP protocol settings.
    type: dict
  virtual_media:
    description:
      - Virtual media protocol settings.
    type: dict
  ipmi:
    description:
      - IPMI protocol settings.
    type: dict
  ntp:
    description:
      - NTP protocol settings.
    type: dict
  snmp:
    description:
      - SNMP protocol settings.
    type: dict
  ssh_timeout:
    description:
      - Cisco OEM SSH timeout setting.
    type: int
  ipmi_over_lan:
    description:
      - Cisco OEM IPMI-over-LAN settings.
    type: dict
  kvm_configuration:
    description:
      - Cisco OEM KVM configuration settings.
    type: dict
  snmp_input_engine_id:
    description:
      - Cisco OEM SNMP input engine ID.
    type: str
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Configure CIMC access services
  cisco.cimc.cimc_imc_access_policy:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    https:
      ProtocolEnabled: true
      Port: 443
    ssh:
      ProtocolEnabled: true
      Port: 22
    ipmi:
      ProtocolEnabled: true
    ssh_timeout: 1800
"""

RETURN = r"""
policy:
  description: Current policy resource after evaluation.
  returned: always
  type: dict
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, strip_none


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        state=dict(type="str", choices=["present"], default="present"),
        manager_id=dict(type="str", default="CIMC"),
        http=dict(type="dict"),
        https=dict(type="dict"),
        ssh=dict(type="dict"),
        kvmip=dict(type="dict"),
        virtual_media=dict(type="dict"),
        ipmi=dict(type="dict"),
        ntp=dict(type="dict"),
        snmp=dict(type="dict"),
        ssh_timeout=dict(type="int"),
        ipmi_over_lan=dict(type="dict"),
        kvm_configuration=dict(type="dict"),
        snmp_input_engine_id=dict(type="str"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    path = "/redfish/v1/Managers/{0}/NetworkProtocol".format(module.params["manager_id"])
    current = client.get_json(path) or {}
    desired = build_desired(module.params)

    if module.check_mode:
        module.exit_json(changed=not _is_already(current, desired), policy=current, desired=desired)

    result = client.patch_if_needed(path, desired, current=current)
    policy = client.get_json(path) if result["changed"] else current
    module.exit_json(changed=result["changed"], policy=policy, desired=desired, response=result.get("response"))


def build_desired(params):
    desired = {}
    for arg_name, resource_name in (
        ("http", "HTTP"),
        ("https", "HTTPS"),
        ("ssh", "SSH"),
        ("kvmip", "KVMIP"),
        ("virtual_media", "VirtualMedia"),
        ("ipmi", "IPMI"),
        ("ntp", "NTP"),
        ("snmp", "SNMP"),
    ):
        if params.get(arg_name) is not None:
            desired[resource_name] = params[arg_name]

    oem_cisco = {}
    if params.get("ssh_timeout") is not None:
        oem_cisco["SSHTimeout"] = params["ssh_timeout"]
    if params.get("ipmi_over_lan") is not None:
        oem_cisco["IPMIOverLan"] = params["ipmi_over_lan"]
    if params.get("kvm_configuration") is not None:
        oem_cisco["KVMConfiguration"] = params["kvm_configuration"]
    if params.get("snmp_input_engine_id") is not None:
        oem_cisco["SNMPInputEngineId"] = params["snmp_input_engine_id"]
    if oem_cisco:
        desired["Oem"] = {"Cisco": oem_cisco}

    return strip_none(desired)


def _is_already(current, desired):
    from ansible_collections.cisco.cimc.plugins.module_utils.cimc import is_subset_equal
    return is_subset_equal(desired, current)


if __name__ == "__main__":
    main()
