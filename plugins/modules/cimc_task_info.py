# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_task_info
short_description: Gather task and task-monitor information from Cisco CIMC
description:
  - Queries Redfish task resources from Cisco CIMC.
  - Supports direct task URIs, task IDs, and task monitor paths.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  task_uri:
    description:
      - Full task URI or relative task path.
    type: str
  task_id:
    description:
      - Task identifier under C(/redfish/v1/TaskService/Tasks).
    type: str
  task_monitor_uri:
    description:
      - Task monitor URI under C(/redfish/v1/TaskService/Oem/TaskMonitor).
    type: str
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Query a task by ID
  cisco.cimc.cimc_task_info:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    task_id: "12"
"""

RETURN = r"""
task:
  description: Returned Redfish task document.
  returned: always
  type: dict
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        task_uri=dict(type="str"),
        task_id=dict(type="str"),
        task_monitor_uri=dict(type="str"),
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        required_one_of=[["task_uri", "task_id", "task_monitor_uri"]],
        mutually_exclusive=[["task_uri", "task_id", "task_monitor_uri"]],
    )
    client = RedfishClient(module)

    path = module.params.get("task_uri")
    if module.params.get("task_id"):
        path = "/redfish/v1/TaskService/Tasks/{0}".format(module.params["task_id"])
    elif module.params.get("task_monitor_uri"):
        path = module.params["task_monitor_uri"]

    response = client.request("GET", path)
    module.exit_json(changed=False, task=response.get("json"), response=response)


if __name__ == "__main__":
    main()
