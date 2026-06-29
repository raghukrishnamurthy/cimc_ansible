# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_log_info
short_description: Gather log service inventory and entries from Cisco CIMC
description:
  - Enumerates Redfish log services for the CIMC manager and can optionally expand log entries.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Redfish manager identifier.
    type: str
    default: CIMC
  expand_entries:
    description:
      - Expand log entries for each discovered log service when the service exposes an entry collection.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(manager_id=dict(type="str", default="CIMC"), expand_entries=dict(type="bool", default=True))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    path = "/redfish/v1/Managers/{0}/LogServices".format(module.params["manager_id"])
    collection, log_services = client.collection_members_optional(path)

    if module.params["expand_entries"]:
        for service in log_services:
            entries_link = service.get("Entries", {}).get("@odata.id") if isinstance(service.get("Entries"), dict) else None
            if entries_link:
                _, entries = client.collection_members_optional(entries_link)
                service["ExpandedEntries"] = entries

    module.exit_json(
        changed=False,
        collection=collection,
        log_services=log_services,
        summary=dict(
            log_service_count=len(log_services),
            service_names=[service.get("Id") for service in log_services if service.get("Id")],
        ),
    )


if __name__ == "__main__":
    main()
