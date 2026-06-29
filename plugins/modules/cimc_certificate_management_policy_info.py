# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_certificate_management_policy_info
short_description: Gather certificate information from Cisco CIMC
description:
  - Lists certificate resources from selected CIMC certificate collections.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  scope:
    description:
      - Certificate scope to retrieve.
    type: str
    choices: [https, ldap, spdm_trust_store]
    default: https
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


SCOPES = {
    "https": "/redfish/v1/Managers/CIMC/NetworkProtocol/HTTPS/Certificates",
    "ldap": "/redfish/v1/AccountService/LDAP/Certificates",
    "spdm_trust_store": "/redfish/v1/Managers/CIMC/Oem/Cisco/SPDMTrustStore/Certificates",
}


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(scope=dict(type="str", choices=sorted(SCOPES), default="https"))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    collection, members = client.collection_members(SCOPES[module.params["scope"]])
    module.exit_json(changed=False, collection=collection, certificates=members)


if __name__ == "__main__":
    main()
