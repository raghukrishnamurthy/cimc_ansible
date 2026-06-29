# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_registry_info
short_description: Gather Cisco CIMC OEM registry data
description:
  - Retrieves Cisco OEM registry resources that are commonly validated in QALI.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  registries:
    description:
      - Explicit registry filenames to query under C(/redfish/v1/Registries/Oem/Cisco/).
    type: list
    elements: str
  include_defaults:
    description:
      - Include the common Cisco OEM registries used by QALI.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec

DEFAULT_REGISTRIES = [
    "Base.1.4.0.json",
    "CiscoUCS.1.0.0.json",
    "CiscoUcsSensorFaults.1.1.0.json",
    "CiscoUcsHsu.1.0.0.json",
    "CiscoUCSStorage.1.0.0.json",
    "CiscoUcsOverallHealthStatus.1.0.0.json",
]


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        registries=dict(type="list", elements="str"),
        include_defaults=dict(type="bool", default=True),
    )
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    names = []
    if module.params["include_defaults"]:
        names.extend(DEFAULT_REGISTRIES)
    if module.params.get("registries"):
        names.extend(module.params["registries"])
    names = list(dict.fromkeys(names))

    results = []
    for name in names:
        path = "/redfish/v1/Registries/Oem/Cisco/{0}".format(name)
        body = client.get_json_optional(path)
        results.append(dict(name=name, path=path, body=body, found=body is not None))

    module.exit_json(
        changed=False,
        registries=results,
        summary=dict(
            requested=len(names),
            found=sum(1 for item in results if item["found"]),
            missing=[item["name"] for item in results if not item["found"]],
        ),
    )


if __name__ == "__main__":
    main()
