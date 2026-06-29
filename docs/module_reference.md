# CIMC Ansible Module Reference

This is a grouped reference for the implemented `cisco.cimc` Ansible modules.

For completeness and Galaxy-readiness analysis, also see:

- [../CIMC_ANSIBLE_MODULES/ansible_galaxy_module_inventory.md](/Users/rkrishn2/Documents/New%20project%207/CIMC_ANSIBLE_MODULES/ansible_galaxy_module_inventory.md)

## Core

| Module | Type | Purpose |
|---|---|---|
| `cimc_rest_api` | raw | arbitrary Redfish or OEM request |
| `cimc_task_info` | info | inspect task or task-monitor state |
| `cimc_registry_info` | info | read standard and OEM registries |
| `cimc_opaque_info` | info | inspect Cisco opaque OEM resource when accessible |

## System And Hardware Inventory

| Module | Type | Purpose |
|---|---|---|
| `cimc_system_info` | info | primary server inventory and summary |
| `cimc_server_profile_info` | info | aggregate server profile style inventory |
| `cimc_chassis_info` | info | chassis details and related links |
| `cimc_manager_info` | info | manager details, Ethernet interfaces, log services |
| `cimc_processor_info` | info | CPU inventory |
| `cimc_memory_info` | info | DIMM inventory |
| `cimc_power_info` | info | chassis power resources and controls |
| `cimc_thermal_info` | info | thermal resources |
| `cimc_sensor_info` | info | sensor inventory and status |
| `cimc_health_info` | info | health rollup |
| `cimc_log_info` | info | log service and log entry views |
| `cimc_event_service_info` | info | event service capabilities |
| `cimc_network_adapter_info` | info | adapter, port, function, manager NIC inventory |
| `cimc_storage_info` | info | controllers, drives, volumes, storage summary |
| `cimc_firmware_info` | info | firmware and software inventory |

## BIOS And Boot

| Module | Type | Purpose |
|---|---|---|
| `cimc_bios_policy` | config | set BIOS attributes, reset defaults, OEM CMOS reset |
| `cimc_bios_policy_info` | info | read BIOS attributes and registry id |
| `cimc_boot_order_policy` | config | persistent boot order |
| `cimc_boot_order_policy_info` | info | current boot order |
| `cimc_one_time_boot_policy` | config | one-time boot override |

## Manager Services And Communications

| Module | Type | Purpose |
|---|---|---|
| `cimc_imc_access_policy` | config | umbrella policy for HTTP/HTTPS/SSH/IPMI/KVM/NTP/SNMP |
| `cimc_imc_access_policy_info` | info | read full manager protocol resource |
| `cimc_ntp_policy` | config | manage NTP |
| `cimc_ntp_policy_info` | info | inspect NTP state |
| `cimc_snmp_policy` | config | manage SNMP |
| `cimc_snmp_policy_info` | info | inspect SNMP state |
| `cimc_syslog_policy` | config | manage syslog destination subscription |
| `cimc_syslog_policy_info` | info | inspect syslog subscriptions |
| `cimc_event_subscription` | config | manage generic Redfish event subscriptions |
| `cimc_event_subscription_info` | info | inspect event subscriptions |

## Identity And Certificates

| Module | Type | Purpose |
|---|---|---|
| `cimc_local_user_policy` | config | create, update, delete local users |
| `cimc_local_user_policy_info` | info | inspect local user state |
| `cimc_certificate_management_policy` | action | CSR, replace, rekey, renew certificate workflows |
| `cimc_certificate_management_policy_info` | info | inspect HTTPS, LDAP, and SPDM trust-store certificates |

## Storage And Virtual Media

| Module | Type | Purpose |
|---|---|---|
| `cimc_storage_policy` | config | storage/volume workflows |
| `cimc_storage_controller_policy` | config | controller-level settings |
| `cimc_internal_storage_policy` | config | Cisco internal storage / FlexFlash operations |
| `cimc_internal_storage_policy_info` | info | inspect internal storage |
| `cimc_drive_action` | action | drive-oriented workflows |
| `cimc_virtual_media_policy` | config | insert or eject virtual media |
| `cimc_virtual_media_policy_info` | info | inspect virtual media slots and mount state |

## Firmware, Install, Power, And Remote Operations

| Module | Type | Purpose |
|---|---|---|
| `cimc_firmware` | action | firmware stage/apply workflow |
| `cimc_firmware_activation` | action | activation flow control |
| `cimc_firmware_rollback` | action | rollback workflow |
| `cimc_install_prep_action` | action | OEM OS-install preparation |
| `cimc_power_action` | action | system power and reset operations |
| `cimc_kvm_action` | action | OEM KVM operations |
| `cimc_tech_support_action` | action | export support bundle |
| `cimc_signing_request_action` | action | OEM signing request workflow |

## Intersight Unified Edge And Host Images

| Module | Type | Purpose |
|---|---|---|
| `intersight_unified_edge_blueprint_info` | info | discover product-owned Unified Edge workload blueprints and required inputs |
| `intersight_os_image_info` | info | list OS ISO records in the Intersight software repository |
| `intersight_os_image_upload` | config | ensure a software repository OS image from local, HTTP/S, NFS, or CIFS sources |
| `intersight_host_image_info` | info | resolve OS vendor, supported version, OS image, SCU image, and optional config file into Unified Edge `OsDetails` |
| `intersight_unified_edge_workload_definition` | config | create or update Unified Edge workload definitions from blueprint references |
| `intersight_unified_edge_workload_definition_info` | info | read workload definitions |
| `intersight_unified_edge_workload_deployment` | config | create, prepare, deploy, and manage workload deployments |
| `intersight_unified_edge_workload_instance_info` | info | read concrete workload instances and deployment status |

## Documentation Notes

- prefer `*_info` modules for discovery and verification
- prefer focused modules like `cimc_ntp_policy` when the domain is narrow
- prefer umbrella modules like `cimc_imc_access_policy` when managing multiple manager services together
- use `cimc_rest_api` only as the fallback path
- treat `cimc_opaque_info` as an advanced OEM path that may be privilege-dependent
