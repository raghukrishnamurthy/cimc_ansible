# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_health_info
short_description: Gather aggregated health and alarm-relevant status from Cisco CIMC
description:
  - Collects the main Redfish status resources that operators typically use for overall health.
  - Surfaces standard Redfish C(Status.Health), C(Status.HealthRollup), sensor health, and log service presence.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: '1'
  manager_id:
    description:
      - Redfish manager identifier.
    type: str
    default: CIMC
  chassis_id:
    description:
      - Redfish chassis identifier.
    type: str
    default: '1'
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        system_id=dict(type="str", default="1"),
        manager_id=dict(type="str", default="CIMC"),
        chassis_id=dict(type="str", default="1"),
    )
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    system = client.get_json("/redfish/v1/Systems/{0}".format(module.params["system_id"])) or {}
    manager = client.get_json("/redfish/v1/Managers/{0}".format(module.params["manager_id"])) or {}
    chassis = client.get_json("/redfish/v1/Chassis/{0}".format(module.params["chassis_id"])) or {}
    _, sensors = client.collection_members_optional("/redfish/v1/Chassis/{0}/Sensors".format(module.params["chassis_id"]))
    _, log_services = client.collection_members_optional("/redfish/v1/Managers/{0}/LogServices".format(module.params["manager_id"]))

    module.exit_json(
        changed=False,
        system_status=system.get("Status"),
        manager_status=manager.get("Status"),
        chassis_status=chassis.get("Status"),
        sensor_summary=_summarize_sensors(sensors),
        log_service_summary=_summarize_log_services(log_services),
        oem_cisco_status=(system.get("Oem") or {}).get("Cisco", {}),
        summary=dict(
            overall_health=_overall_health([
                (system.get("Status") or {}).get("HealthRollup"),
                (system.get("Status") or {}).get("Health"),
                (manager.get("Status") or {}).get("Health"),
                (chassis.get("Status") or {}).get("Health"),
            ]),
            system_health=(system.get("Status") or {}).get("Health"),
            system_health_rollup=(system.get("Status") or {}).get("HealthRollup"),
            manager_health=(manager.get("Status") or {}).get("Health"),
            chassis_health=(chassis.get("Status") or {}).get("Health"),
            sensor_alert_count=_summarize_sensors(sensors)["non_ok_count"],
            log_service_count=len(log_services),
        ),
    )


def _summarize_sensors(sensors):
    health_values = []
    non_ok_count = 0
    for sensor in sensors:
        health = (sensor.get("Status") or {}).get("Health")
        if health:
            health_values.append(health)
        if health not in (None, "OK"):
            non_ok_count += 1
    return dict(
        count=len(sensors),
        health_values=sorted(set(health_values)),
        non_ok_count=non_ok_count,
    )


def _summarize_log_services(log_services):
    return dict(
        count=len(log_services),
        ids=[item.get("Id") for item in log_services if item.get("Id")],
    )


def _overall_health(values):
    ordered = ["OK", "Warning", "Critical"]
    present = [value for value in values if value in ordered]
    if not present:
        return None
    return max(present, key=ordered.index)


if __name__ == "__main__":
    main()
