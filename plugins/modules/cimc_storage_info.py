# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_storage_info
short_description: Gather storage topology information from Cisco CIMC
description:
  - Enumerates storage controllers and optionally expands drives and volumes.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  system_id:
    description:
      - Redfish system identifier.
    type: str
    default: 1
  expand:
    description:
      - Expand controllers to include drive and volume members.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

RETURN = r"""
summary:
  description: Compact storage summary derived from expanded controller, drive, and volume resources.
  returned: always
  type: dict
storage:
  description: Expanded storage controller resources.
  returned: always
  type: list
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(system_id=dict(type="str", default="1"), expand=dict(type="bool", default=True))
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)
    collection_path = "/redfish/v1/Systems/{0}/Storage".format(module.params["system_id"])
    collection, controllers = client.collection_members(collection_path)
    if module.params["expand"]:
        for controller in controllers:
            drives = controller.get("Drives", [])
            controller["ExpandedDrives"] = [client.get_json(item["@odata.id"]) for item in drives if isinstance(item, dict) and item.get("@odata.id")]
            volume_link = controller.get("Volumes", {}).get("@odata.id") if isinstance(controller.get("Volumes"), dict) else None
            if volume_link:
                _, volumes = client.collection_members(volume_link)
                controller["ExpandedVolumes"] = volumes
    module.exit_json(
        changed=False,
        collection=collection,
        storage=controllers,
        summary=_build_storage_summary(controllers),
    )


def _build_storage_summary(controllers):
    summary = dict(
        controller_count=len(controllers),
        drive_count=0,
        present_drive_count=0,
        absent_drive_count=0,
        healthy_drive_count=0,
        volume_count=0,
        controllers=[],
    )
    for controller in controllers:
        expanded_drives = controller.get("ExpandedDrives", [])
        expanded_volumes = controller.get("ExpandedVolumes", [])
        drive_count = len(expanded_drives)
        volume_count = len(expanded_volumes)
        present_drives = 0
        absent_drives = 0
        healthy_drives = 0
        drive_media_types = []
        populated_slots = []
        volume_names = []
        raid_types = []

        for drive in expanded_drives:
            status = drive.get("Status", {})
            state = status.get("State")
            if state == "Absent":
                absent_drives += 1
            else:
                present_drives += 1
            if status.get("Health") == "OK":
                healthy_drives += 1
            media_type = drive.get("MediaType")
            if media_type and media_type not in drive_media_types:
                drive_media_types.append(media_type)
            service_label = (
                drive.get("PhysicalLocation", {})
                .get("PartLocation", {})
                .get("ServiceLabel")
            )
            if service_label and state != "Absent":
                populated_slots.append(service_label)

        for volume in expanded_volumes:
            name = volume.get("Name") or volume.get("DisplayName") or volume.get("Id")
            if name:
                volume_names.append(name)
            raid_type = volume.get("RAIDType")
            if raid_type and raid_type not in raid_types:
                raid_types.append(raid_type)

        summary["drive_count"] += drive_count
        summary["present_drive_count"] += present_drives
        summary["absent_drive_count"] += absent_drives
        summary["healthy_drive_count"] += healthy_drives
        summary["volume_count"] += volume_count
        summary["controllers"].append(
            dict(
                id=controller.get("Id"),
                name=controller.get("Name"),
                model=_first_storage_controller_value(controller, "Model"),
                firmware_version=_first_storage_controller_value(controller, "FirmwareVersion"),
                controller_type=_first_storage_controller_oem_value(controller, "ControllerType"),
                controller_status=_first_storage_controller_oem_value(controller, "ControllerStatus"),
                supported_raid_types=_first_storage_controller_value(controller, "SupportedRAIDTypes", []),
                drive_count=drive_count,
                present_drive_count=present_drives,
                absent_drive_count=absent_drives,
                volume_count=volume_count,
                drive_media_types=drive_media_types,
                populated_slots=populated_slots,
                volume_names=volume_names,
                raid_types=raid_types,
            )
        )
    return summary


def _first_storage_controller_value(controller, key, default=None):
    controllers = controller.get("StorageControllers", [])
    if not controllers:
        return default
    return controllers[0].get(key, default)


def _first_storage_controller_oem_value(controller, key, default=None):
    controllers = controller.get("StorageControllers", [])
    if not controllers:
        return default
    return controllers[0].get("Oem", {}).get("Cisco", {}).get(key, default)


if __name__ == "__main__":
    main()
