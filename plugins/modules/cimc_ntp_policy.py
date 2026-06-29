# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_ntp_policy
short_description: Configure NTP settings on Cisco CIMC
description:
  - Configures the NTP section of the ManagerNetworkProtocol Redfish resource.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Manager identifier.
    type: str
    default: CIMC
  ntp_enabled:
    description:
      - Whether NTP is enabled.
    type: bool
  ntp_servers:
    description:
      - Ordered list of NTP servers.
    type: list
    elements: str
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Configure NTP
  cisco.cimc.cimc_ntp_policy:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    ntp_enabled: true
    ntp_servers:
      - 10.10.10.10
      - 10.10.10.11
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        manager_id=dict(type="str", default="CIMC"),
        ntp_enabled=dict(type="bool"),
        ntp_servers=dict(type="list", elements="str"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    path = "/redfish/v1/Managers/{0}/NetworkProtocol".format(module.params["manager_id"])
    current = client.get_json(path) or {}
    desired = {"NTP": {}}
    if module.params.get("ntp_enabled") is not None:
        desired["NTP"]["ProtocolEnabled"] = module.params["ntp_enabled"]
    if module.params.get("ntp_servers") is not None:
        desired["NTP"]["NTPServers"] = module.params["ntp_servers"]

    if module.check_mode:
        from ansible_collections.cisco.cimc.plugins.module_utils.cimc import is_subset_equal
        module.exit_json(changed=not is_subset_equal(desired, current), ntp=current.get("NTP"), desired=desired["NTP"])

    result = client.patch_if_needed(path, desired, current=current)
    updated = client.get_json(path) if result["changed"] else current
    module.exit_json(changed=result["changed"], ntp=updated.get("NTP"), desired=desired["NTP"], response=result.get("response"))


if __name__ == "__main__":
    main()
