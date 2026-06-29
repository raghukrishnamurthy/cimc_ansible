# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_snmp_policy
short_description: Configure SNMP settings on Cisco CIMC
description:
  - Configures the SNMP section of the ManagerNetworkProtocol resource.
  - Exposes both standard Redfish SNMP fields and Cisco OEM input engine settings.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Manager identifier.
    type: str
    default: CIMC
  enabled:
    description:
      - Whether SNMP is enabled.
    type: bool
  port:
    description:
      - SNMP port.
    type: int
  community_strings:
    description:
      - Community string objects.
    type: list
    elements: dict
  enable_snmp_v1:
    description:
      - Whether SNMPv1 is enabled.
    type: bool
  enable_snmp_v2c:
    description:
      - Whether SNMPv2c is enabled.
    type: bool
  enable_snmp_v3:
    description:
      - Whether SNMPv3 is enabled.
    type: bool
  snmp_input_engine_id:
    description:
      - Cisco OEM SNMP input engine ID.
    type: str
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Configure SNMP
  cisco.cimc.cimc_snmp_policy:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    enabled: true
    port: 161
    enable_snmp_v3: true
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, is_subset_equal, strip_none


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        manager_id=dict(type="str", default="CIMC"),
        enabled=dict(type="bool"),
        port=dict(type="int"),
        community_strings=dict(type="list", elements="dict"),
        enable_snmp_v1=dict(type="bool"),
        enable_snmp_v2c=dict(type="bool"),
        enable_snmp_v3=dict(type="bool"),
        snmp_input_engine_id=dict(type="str"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    path = "/redfish/v1/Managers/{0}/NetworkProtocol".format(module.params["manager_id"])
    current = client.get_json(path) or {}
    desired = build_desired(module.params)

    if module.check_mode:
        module.exit_json(changed=not is_subset_equal(desired, current), snmp=current.get("SNMP"), desired=desired)

    result = client.patch_if_needed(path, desired, current=current)
    updated = client.get_json(path) if result["changed"] else current
    module.exit_json(changed=result["changed"], snmp=updated.get("SNMP"), desired=desired, response=result.get("response"))


def build_desired(params):
    desired = {"SNMP": {}}
    if params.get("enabled") is not None:
        desired["SNMP"]["ProtocolEnabled"] = params["enabled"]
    if params.get("port") is not None:
        desired["SNMP"]["Port"] = params["port"]
    if params.get("community_strings") is not None:
        desired["SNMP"]["CommunityStrings"] = params["community_strings"]
    if params.get("enable_snmp_v1") is not None:
        desired["SNMP"]["EnableSNMPv1"] = params["enable_snmp_v1"]
    if params.get("enable_snmp_v2c") is not None:
        desired["SNMP"]["EnableSNMPv2c"] = params["enable_snmp_v2c"]
    if params.get("enable_snmp_v3") is not None:
        desired["SNMP"]["EnableSNMPv3"] = params["enable_snmp_v3"]
    if params.get("snmp_input_engine_id") is not None:
        desired["Oem"] = {"Cisco": {"SNMPInputEngineId": params["snmp_input_engine_id"]}}
    return strip_none(desired)


if __name__ == "__main__":
    main()
