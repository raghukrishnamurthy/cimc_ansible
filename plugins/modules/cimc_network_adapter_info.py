# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_network_adapter_info
short_description: Gather Cisco CIMC network adapter inventory
description:
  - Discovers network adapter inventory from Cisco CIMC without requiring callers
    to know the underlying Redfish URIs.
  - Prefers chassis-scoped C(NetworkAdapters) resources and can optionally expand
    related Ethernet interfaces and network ports.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  chassis_id:
    description:
      - Redfish chassis identifier.
    type: str
    default: '1'
  system_id:
    description:
      - Redfish system identifier used to collect related system interfaces.
    type: str
    default: '1'
  expand:
    description:
      - Expand related network ports, system network interfaces, and manager
        Ethernet interfaces when available.
    type: bool
    default: true
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Collect network adapter inventory
  cisco.cimc.cimc_network_adapter_info:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
"""

RETURN = r"""
network_adapters:
  description: Expanded network adapter resources discovered from the chassis.
  returned: always
  type: list
system_network_interfaces:
  description: Expanded system network interfaces when present.
  returned: always
  type: list
manager_ethernet_interfaces:
  description: Expanded CIMC manager Ethernet interfaces when present.
  returned: always
  type: list
summary:
  description: Compact network adapter summary derived from adapter, port, and function resources.
  returned: always
  type: dict
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        chassis_id=dict(type="str", default="1"),
        system_id=dict(type="str", default="1"),
        expand=dict(type="bool", default=True),
    )
    module = AnsibleModule(argument_spec=argument_spec)
    client = RedfishClient(module)

    chassis_id = module.params["chassis_id"]
    system_id = module.params["system_id"]

    adapter_collection_path = "/redfish/v1/Chassis/{0}/NetworkAdapters".format(chassis_id)
    adapter_collection = client.get_json_optional(adapter_collection_path)
    adapters = _collection_members_optional(client, adapter_collection)

    system_network_interfaces = _expand_collection(
        client,
        "/redfish/v1/Systems/{0}/NetworkInterfaces".format(system_id),
        module.params["expand"],
    )
    manager_ethernet_interfaces = _expand_collection(
        client,
        "/redfish/v1/Managers/CIMC/EthernetInterfaces",
        module.params["expand"],
    )

    if module.params["expand"]:
        for adapter in adapters:
            _expand_adapter_members(client, adapter)

    module.exit_json(
        changed=False,
        adapter_collection=adapter_collection,
        network_adapters=adapters,
        system_network_interfaces=system_network_interfaces,
        manager_ethernet_interfaces=manager_ethernet_interfaces,
        summary=_build_network_summary(adapters, system_network_interfaces, manager_ethernet_interfaces),
    )


def _collection_members_optional(client, collection):
    if not isinstance(collection, dict):
        return []
    members = []
    for item in collection.get("Members", []):
        if not isinstance(item, dict) or not item.get("@odata.id"):
            continue
        body = client.get_json_optional(item["@odata.id"])
        if isinstance(body, dict):
            members.append(body)
    return members


def _expand_collection(client, path, expand):
    collection = client.get_json_optional(path)
    if not expand:
        return collection or {}
    return _collection_members_optional(client, collection)


def _expand_adapter_members(client, adapter):
    ports_link = adapter.get("NetworkPorts", {}).get("@odata.id") if isinstance(adapter.get("NetworkPorts"), dict) else None
    functions_link = adapter.get("NetworkDeviceFunctions", {}).get("@odata.id") if isinstance(adapter.get("NetworkDeviceFunctions"), dict) else None
    assembly_link = adapter.get("Assembly", {}).get("@odata.id") if isinstance(adapter.get("Assembly"), dict) else None

    if ports_link:
        adapter["ExpandedNetworkPorts"] = _collection_members_optional(client, client.get_json_optional(ports_link))
    if functions_link:
        adapter["ExpandedNetworkDeviceFunctions"] = _collection_members_optional(client, client.get_json_optional(functions_link))
    if assembly_link:
        adapter["ExpandedAssembly"] = client.get_json_optional(assembly_link)


def _build_network_summary(adapters, system_network_interfaces, manager_ethernet_interfaces):
    summary = dict(
        adapter_count=len(adapters),
        system_network_interface_count=len(system_network_interfaces),
        manager_ethernet_interface_count=len(manager_ethernet_interfaces),
        ethernet_function_count=0,
        fibre_channel_function_count=0,
        adapters=[],
        manager_interfaces=[],
    )

    for adapter in adapters:
        expanded_ports = adapter.get("ExpandedNetworkPorts", [])
        expanded_functions = adapter.get("ExpandedNetworkDeviceFunctions", [])
        up_ports = []
        down_ports = []
        function_ids = []
        function_types = []

        for port in expanded_ports:
            port_name = port.get("Name") or port.get("Id")
            if port.get("LinkStatus") == "Up":
                up_ports.append(port_name)
            else:
                down_ports.append(port_name)

        for function in expanded_functions:
            function_ids.append(function.get("Id"))
            function_type = function.get("NetDevFuncType")
            if function_type and function_type not in function_types:
                function_types.append(function_type)
            if function_type == "Ethernet":
                summary["ethernet_function_count"] += 1
            elif function_type == "FibreChannelOverEthernet":
                summary["fibre_channel_function_count"] += 1

        summary["adapters"].append(
            dict(
                id=adapter.get("Id"),
                name=adapter.get("Name"),
                model=adapter.get("Model"),
                manufacturer=adapter.get("Manufacturer"),
                serial_number=adapter.get("SerialNumber"),
                status=adapter.get("Status", {}),
                port_count=len(expanded_ports),
                up_port_count=len(up_ports),
                down_port_count=len(down_ports),
                up_ports=up_ports,
                down_ports=down_ports,
                function_count=len(expanded_functions),
                function_ids=function_ids,
                function_types=function_types,
                firmware_version=_first_controller_firmware(adapter),
            )
        )

    for interface in manager_ethernet_interfaces:
        ipv4_addresses = [item.get("Address") for item in interface.get("IPv4Addresses", []) if item.get("Address")]
        summary["manager_interfaces"].append(
            dict(
                id=interface.get("Id"),
                hostname=interface.get("HostName"),
                mac_address=interface.get("MACAddress"),
                ipv4_addresses=ipv4_addresses,
                speed_mbps=interface.get("SpeedMbps"),
                nic_mode=interface.get("Oem", {}).get("Cisco", {}).get("NICProperties", {}).get("NICMode"),
                vlan_enabled=interface.get("VLAN", {}).get("VLANEnable"),
            )
        )

    return summary


def _first_controller_firmware(adapter):
    controllers = adapter.get("Controllers", [])
    if not controllers:
        return None
    return controllers[0].get("FirmwarePackageVersion")


if __name__ == "__main__":
    main()
