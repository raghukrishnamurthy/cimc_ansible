# CIMC Ansible Galaxy Module Inventory

This document inventories the current `cisco.cimc` module surface as if it were being prepared for Ansible Galaxy publication.

It is meant to answer three questions:

- what modules exist today
- what user-facing domain each module covers
- what still appears to be missing for a strong Galaxy release

## Scope Legend

- `info`: read-only inventory or state retrieval
- `config`: idempotent desired-state configuration
- `action`: imperative workflow or operation
- `raw`: escape-hatch module for arbitrary Redfish or OEM URIs

## Current Implemented Modules

| Module | Category | Scope | Primary URI / Resource | Standard vs OEM | Notes |
|---|---|---|---|---|---|
| `cimc_rest_api` | Core | raw | arbitrary Redfish or OEM URI | Both | fallback module for unsupported resources |
| `cimc_task_info` | Core | info | `TaskService`, task monitor URIs | Both | async task and job inspection |
| `cimc_registry_info` | Core | info | `Registries`, OEM registries | Both | useful for message decoding and schema discovery |
| `cimc_opaque_info` | Core | info | Cisco opaque resources | OEM | direct Cisco OEM inspection module |
| `cimc_system_info` | System inventory | info | `Systems/<id>` | Both | includes summary plus links to manager/chassis |
| `cimc_server_profile_info` | System inventory | info | system aggregate views | Both | higher-level server profile style inventory |
| `cimc_chassis_info` | System inventory | info | `Chassis/<id>` | Both | chassis state, linked power/thermal context |
| `cimc_manager_info` | Manager inventory | info | `Managers/CIMC` | Both | manager state, Ethernet interfaces, log services |
| `cimc_processor_info` | Hardware inventory | info | `Processors` | Standard | CPU inventory and health |
| `cimc_memory_info` | Hardware inventory | info | `Memory` | Standard | DIMM inventory and health |
| `cimc_power_info` | Hardware inventory | info | `Power` | Standard | power supplies and power state views |
| `cimc_thermal_info` | Hardware inventory | info | `Thermal` | Standard | fans and thermal state |
| `cimc_sensor_info` | Hardware inventory | info | sensor collections | Standard | sensor inventory and status |
| `cimc_health_info` | Health | info | aggregated status views | Both | rolls up Redfish and related health data |
| `cimc_log_info` | Logs | info | `LogServices`, log entries | Standard | log-service inventory and log access |
| `cimc_event_service_info` | Events | info | `EventService` | Standard | event service capability inspection |
| `cimc_network_adapter_info` | Network inventory | info | `Chassis/<id>/NetworkAdapters`, `Managers/CIMC/EthernetInterfaces` | Both | now includes compact network summary |
| `cimc_storage_info` | Storage inventory | info | `Systems/<id>/Storage` | Both | now includes compact storage summary |
| `cimc_firmware_info` | Firmware | info | `UpdateService`, `FirmwareInventory` | Both | firmware and software inventory |
| `cimc_bios_policy` | BIOS | config | `Systems/<id>/Bios` | Both | BIOS token/settings config, includes OEM reset CMOS support |
| `cimc_bios_policy_info` | BIOS | info | `Systems/<id>/Bios` | Both | current BIOS state and values |
| `cimc_boot_order_policy` | Boot | config | `Systems/<id>` boot properties | Standard | persistent boot order |
| `cimc_boot_order_policy_info` | Boot | info | `Systems/<id>` boot properties | Standard | read boot order state |
| `cimc_one_time_boot_policy` | Boot | config | `Systems/<id>` boot override | Standard | one-time boot configuration |
| `cimc_imc_access_policy` | Manager services | config | `Managers/CIMC/NetworkProtocol` | Both | umbrella policy for HTTP/HTTPS/SSH/IPMI/KVM/NTP/SNMP |
| `cimc_imc_access_policy_info` | Manager services | info | `Managers/CIMC/NetworkProtocol` | Both | read full manager protocol/service config |
| `cimc_ntp_policy` | Time service | config | `Managers/CIMC/NetworkProtocol/NTP` via patch | Standard | focused NTP API |
| `cimc_ntp_policy_info` | Time service | info | `Managers/CIMC/NetworkProtocol` | Standard | NTP state view |
| `cimc_snmp_policy` | SNMP | config | `Managers/CIMC/NetworkProtocol/SNMP` via patch | Both | SNMP plus Cisco OEM engine ID |
| `cimc_snmp_policy_info` | SNMP | info | `Managers/CIMC/NetworkProtocol` | Both | SNMP state view |
| `cimc_syslog_policy` | Syslog | config | `EventService/Subscriptions` | Both | syslog destination management, includes OEM test action |
| `cimc_syslog_policy_info` | Syslog | info | `EventService/Subscriptions` | Both | syslog subscription inspection |
| `cimc_event_subscription` | Events | config | `EventService/Subscriptions` | Both | generic Redfish and syslog event subscriptions |
| `cimc_event_subscription_info` | Events | info | `EventService/Subscriptions` | Both | subscription inventory |
| `cimc_local_user_policy` | Identity | config | `AccountService/Accounts` | Both | local account create/update/delete |
| `cimc_local_user_policy_info` | Identity | info | `AccountService/Accounts` | Both | local account state |
| `cimc_certificate_management_policy` | Certificates | action | `CertificateService`, certificate actions | Both | CSR, replace, rekey, renew |
| `cimc_certificate_management_policy_info` | Certificates | info | certificate collections | Both | HTTPS, LDAP, SPDM trust store scopes |
| `cimc_storage_policy` | Storage config | config | storage controllers, drives, volumes | Both | virtual drive and storage policy workflows |
| `cimc_storage_controller_policy` | Storage config | config | storage controller resources | Both | controller-level settings/actions |
| `cimc_internal_storage_policy` | Internal storage | config | Cisco internal storage resources | OEM | FlexFlash and internal media workflows |
| `cimc_internal_storage_policy_info` | Internal storage | info | Cisco internal storage resources | OEM | internal storage state |
| `cimc_drive_action` | Storage actions | action | drive and controller actions | Both | drive-oriented workflows |
| `cimc_virtual_media_policy` | Virtual media | config | virtual media resources | Standard | insert/eject remote media |
| `cimc_virtual_media_policy_info` | Virtual media | info | virtual media resources | Standard | mounted media inspection |
| `cimc_power_action` | Power | action | `ComputerSystem.Reset` | Standard | on/off/cycle/reset server |
| `cimc_firmware` | Firmware | action | `UpdateService` | Both | stage/apply firmware |
| `cimc_firmware_activation` | Firmware | action | update activation flows | Both | activation timing / install progression |
| `cimc_firmware_rollback` | Firmware | action | rollback flows | Both | supported rollback workflows |
| `cimc_install_prep_action` | OS install | action | Cisco OEM install prep action | OEM | prepare system for OS install |
| `cimc_tech_support_action` | Support | action | Cisco OEM tech-support export | OEM | export support bundle |
| `cimc_signing_request_action` | Certificates | action | Cisco OEM signing request action | OEM | OEM signing request workflow |
| `cimc_kvm_action` | Remote ops | action | Cisco OEM KVM action | OEM | KVM reset and related remote-console ops |

## Domain Coverage Summary

| Domain | Coverage Today | Notes |
|---|---|---|
| System inventory | Strong | good set of hardware and manager inventory modules |
| Health and logs | Strong | health, sensors, thermal, power, logs, event service present |
| BIOS and boot | Strong | BIOS, boot order, and one-time boot covered |
| Storage | Strong | inventory, controller policy, drive action, internal storage present |
| Firmware management | Strong | info, update, activation, rollback present |
| Manager communication services | Strong | umbrella manager access module plus focused NTP/SNMP/syslog modules |
| Events and subscriptions | Strong | generic event subscription and syslog-backed event subscriptions present |
| Identity and certificates | Moderate to strong | local users and certificate workflows present |
| Remote operations | Moderate | power, KVM, virtual media, support bundle present |
| OS install | Moderate | install prep action exists, but broader workflow coverage is still thin |
| Network adapter inventory | Strong | inventory is good, config coverage is still limited |
| Network adapter configuration | Weak | mostly inventory today, not deep VIC/vNIC/vHBA policy modules yet |

## Most Obvious Missing Modules

These are the gaps that stand out if the collection is evaluated as a polished Ansible Galaxy package.

### High-value missing modules

| Proposed Module | Why It Matters | Likely Resource Basis |
|---|---|---|
| `cimc_management_interface_info` | cleaner focused API for management IP, MAC, VLAN, gateway, hostname | `Managers/CIMC/EthernetInterfaces` |
| `cimc_management_network_policy` | explicit manager NIC/network configuration module instead of only broad `imc_access_policy` | manager Ethernet interface resources |
| `cimc_account_service_info` | visibility into account service settings beyond local users | `AccountService` |
| `cimc_session_service_info` | useful operational view for sessions and limits | `SessionService`, `Sessions` |
| `cimc_session_service_policy` | session timeout / service policy style config | `SessionService` |
| `cimc_ldap_policy` | external auth integration is expected in enterprise BMC collections | `AccountService/LDAP` or OEM equivalent |
| `cimc_dns_policy` | hostname, DNS, and name-server management often expected as a first-class module | manager Ethernet interface / network resources |
| `cimc_http_policy` and `cimc_https_policy` | optional convenience wrappers for users who prefer narrow modules | `ManagerNetworkProtocol` |
| `cimc_ssh_policy` | same reason as above | `ManagerNetworkProtocol` |
| `cimc_ipmi_policy` | same reason as above | `ManagerNetworkProtocol` |

### Network and adapter gaps

| Proposed Module | Why It Matters | Likely Resource Basis |
|---|---|---|
| `cimc_adapter_policy` | actual adapter/VIC config, not just inventory | `NetworkAdapter`, Cisco OEM VIC config |
| `cimc_ethernet_interface_policy` | configure device-function ethernet settings | `NetworkDeviceFunction` |
| `cimc_fc_interface_policy` | configure FC or vHBA style settings | `NetworkDeviceFunction` with FC/FCoE |
| `cimc_network_port_info` | direct port-oriented inventory API can be easier than full adapter expansion | `NetworkPorts` |

### Storage specialization gaps

| Proposed Module | Why It Matters | Likely Resource Basis |
|---|---|---|
| `cimc_storage_volume_info` | users may want volumes without full controller expansion | `Volumes` |
| `cimc_drive_info` | easier direct drive reporting and filtering | `Drives` |
| `cimc_raid_volume_policy` | clearer RAID virtual-drive lifecycle API | controller/volume resources |

### OS install and workflow gaps

| Proposed Module | Why It Matters | Likely Resource Basis |
|---|---|---|
| `cimc_os_install_workflow` | end-to-end install orchestration is often what operators actually want | install prep + virtual media + one-time boot + task tracking |
| `cimc_install_status_info` | inspect install-related tasks and readiness | task and OEM action results |

## Documentation Gaps For Galaxy Readiness

The collection is already broad enough to package, but the documentation still needs hardening to feel mature on Galaxy.

### Highest-value documentation work

- make sure every module has:
  - clear `DOCUMENTATION`
  - useful `EXAMPLES`
  - meaningful `RETURN`
- add a top-level support matrix:
  - supported CIMC generations
  - tested firmware releases
  - DMTF-only vs Cisco OEM-backed modules
- add a quickstart section:
  - local collection install
  - inventory example
  - first `*_info` playbook
  - first config example
- add a module chooser section:
  - when to use a focused module
  - when to use `cimc_imc_access_policy`
  - when to fall back to `cimc_rest_api`

## Recommended Galaxy Positioning

If published now, the collection can honestly be described as:

- a Cisco CIMC Redfish and OEM Ansible collection
- strong in inventory, BIOS/boot, storage, firmware, manager services, and support operations
- still expanding in management-network specialization, external auth, and adapter configuration depth

## Suggested Next Documentation Artifacts

- `docs/module_quickstart.md`
- `docs/module_to_redfish_uri_map.md`
- `docs/oem_features_and_actions.md`
- per-domain example playbooks for:
  - manager services
  - storage
  - firmware
  - BIOS
  - virtual media
