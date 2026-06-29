# CIMC Ansible Module Matrix

This matrix defines a Cisco CIMC Ansible collection that follows the structure of Cisco Intersight modules while targeting Dell OpenManage-level functional coverage.

## Principles

- Use small, focused modules.
- Prefer standard Redfish resources first.
- Use Cisco OEM resources and actions where CIMC functionality extends beyond DMTF.
- Keep one raw fallback module: `cimc_rest_api`.
- Add `*_info` partners for all major config and action domains.
- Treat task polling as a shared collection capability, not a one-off behavior.

## Foundational Modules

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_rest_api` | Raw GET/POST/PATCH/DELETE against arbitrary Redfish or OEM URIs | Fills gaps beyond Dell `redfish_*` modules | Generic Redfish + Cisco OEM | P0 |
| `cimc_task_info` | Query task/job status and task monitor URIs | `idrac_lifecycle_controller_job_status_info` | `/redfish/v1/TaskService`, `/redfish/v1/TaskService/Oem/TaskMonitor/*` | P0 |
| `cimc_event_subscription` | Manage Redfish event subscriptions | `redfish_event_subscription` | `/redfish/v1/EventService/Subscriptions` | P0 |
| `cimc_service_info` | Service root, versions, supported links, OEM capabilities | `idrac_system_info` subset | `/redfish/v1`, `ServiceRoot`, OEM links | P1 |
| `cimc_oem_feature_info` | Surface model/OEM capability flags for conditional automation | No strong Dell equivalent | `oem_features.h`, platform-specific OEM exposure | P1 |

## Inventory And Health

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_server_profile_info` | Overall system inventory, power, boot, OEM state | `idrac_system_info` | `ComputerSystem`, `Chassis`, `Manager` | P0 |
| `cimc_chassis_info` | Chassis, thermal, power, sensors, LEDs | `idrac_system_info` + sensor views | `Chassis`, `Power`, `Thermal`, `Sensor` | P1 |
| `cimc_processor_info` | CPU inventory and health | `idrac_system_info` | `Processor` | P1 |
| `cimc_memory_info` | DIMM inventory, health, unlock-related state | `idrac_system_info` | `Memory` | P1 |
| `cimc_storage_info` | Controllers, drives, volumes, FlexFlash/internal storage | `idrac_storage_volume`, `idrac_redfish_storage_controller` | `Storage*`, `SimpleStorage`, `VolumeFlexFlash`, OEM storage resources | P0 |
| `cimc_adapter_info` | Network adapters, ports, device functions, assembly | `idrac_system_info` partial | `NetworkAdapter`, `NetworkPort`, `NetworkDeviceFunction`, `Assembly` | P1 |
| `cimc_firmware_info` | Firmware and software inventory | `idrac_firmware_info` | `/redfish/v1/UpdateService/FirmwareInventory`, `/SoftwareInventory` | P0 |
| `cimc_log_service_info` | Enumerate log services and log entries | `idrac_lifecycle_controller_logs` partial | `LogService`, related entries | P1 |

## Identity, Access, And Trust

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_local_user_policy` | Create, update, delete local users and roles | `idrac_user` | `AccountService`, `ManagerAccount`, `Roles` | P0 |
| `cimc_local_user_policy_info` | Read local user and role state | `idrac_user_info` | `AccountService/Accounts`, `Roles` | P1 |
| `cimc_session_policy` | Manage session-service settings, limits, policies | `idrac_session` partial | `SessionService` | P1 |
| `cimc_session_info` | List and inspect active sessions | `idrac_session` partial | `SessionService`, `Sessions` | P1 |
| `cimc_ldap_policy` | Configure external directory / LDAP settings | Dell external auth equivalents | `AccountService` external provider paths | P0 |
| `cimc_certificate_management_policy` | Import, replace, renew, rekey service certificates | `idrac_certificates` | `CertificateService`, `CertificateLocations`, `Certificate` | P0 |
| `cimc_spdm_trust_store_policy` | Manage SPDM trust store certificates | Dell has no direct peer | `/Managers/CIMC/Oem/Cisco/SPDMTrustStore/Certificates` | P1 |
| `cimc_imc_access_policy` | Configure HTTP/HTTPS/SSH/KVM/IPMI and manager access services | `idrac_network`, `idrac_network_attributes` | `ManagerNetworkProtocol`, related OEM actions | P0 |

## Network And Platform Services

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_ntp_policy` | NTP enablement, timezone, server settings | `idrac_timezone_ntp` | Manager service/network resources, OEM properties as needed | P0 |
| `cimc_syslog_policy` | Syslog and secure syslog configuration | `idrac_syslog` | Manager/OEM logging configuration | P0 |
| `cimc_snmp_policy` | SNMP settings, users, traps | Dell SNMP-oriented attribute modules | Manager/OEM SNMP properties | P1 |
| `cimc_smtp_policy` | SMTP and alert-recipient configuration | Dell alerting equivalents | Manager/OEM email notification properties | P2 |
| `cimc_dns_policy` | DNS and hostname-related settings | `idrac_network` subset | EthernetInterface / manager NIC config | P1 |
| `cimc_ipmi_over_lan_policy` | IPMI-over-LAN settings | `idrac_network_attributes` subset | Manager network protocol / OEM | P2 |

## BIOS And Boot

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_bios_policy` | Manage BIOS token settings and defaults | `idrac_bios` | `Bios`, BIOS-related OEM tokens | P0 |
| `cimc_bios_policy_info` | Read current BIOS and pending BIOS values | `idrac_bios` info flows | BIOS resources, Cisco opaque/token mapping where needed | P0 |
| `cimc_boot_order_policy` | Persistent boot order and boot device policy | `idrac_boot` | `ComputerSystem.Boot`, BIOS/OEM boot representations | P0 |
| `cimc_one_time_boot_policy` | One-time boot device override | `idrac_boot` one-time boot | `ComputerSystem.Boot` + OEM boot state | P1 |
| `cimc_san_boot_policy` | SAN boot entry creation and updates | Dell has narrower coverage | BIOS/OEM boot data and adapter/FC resources | P1 |
| `cimc_iscsi_boot_policy` | iSCSI boot configuration | Dell partial equivalents | BIOS/OEM boot data and network resources | P1 |

## Power And Server Actions

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_power_policy` | Power restore and capped/policy settings | `redfish_powerstate` + Dell power attrs | `Power`, `Control`, OEM power flags | P1 |
| `cimc_power_action` | Power on/off/cycle/reset server | `redfish_powerstate` | `ComputerSystem.Reset` | P0 |
| `cimc_indicator_led_policy` | Manage locator/indicator LED state | Dell action/info equivalents | `IndicatorLED` on system/chassis | P1 |
| `cimc_reset_action` | Reset CIMC / BMC-level reset workflows | `idrac_reset` | `Manager.Reset` or OEM reset action | P0 |
| `cimc_install_prep_action` | Prepare OS install / installer boot workflow | No direct Dell peer | OEM `PrepareOSInstall` action | P1 |

## Firmware And Async Workflows

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_firmware` | Upload/stage/apply firmware updates | `idrac_firmware`, `redfish_firmware` | `UpdateService.SimpleUpdate`, `StartUpdate`, OEM `UCSUpdate` | P0 |
| `cimc_firmware_activation` | Control activation timing such as immediate or next boot | Dell firmware job orchestration | `UpdateService` + OEM start image/version actions | P1 |
| `cimc_firmware_rollback` | Roll back supported firmware components | `redfish_firmware_rollback` | `UpdateService` and OEM-specific rollback support | P2 |
| `cimc_firmware_info` | Inspect current, pending, and staged firmware state | `idrac_firmware_info` | `FirmwareInventory`, task state, OEM update metadata | P0 |

## Storage And Media

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_storage_policy` | Create/delete/update virtual drives and controller policy | `idrac_storage_volume` | `Storage`, `Volumes`, controller OEM resources | P0 |
| `cimc_storage_controller_policy` | Controller-level settings and actions | `idrac_redfish_storage_controller` | controller resources, OEM controller reset actions | P0 |
| `cimc_drive_action` | Secure erase, hot spare, prepare-remove, unlock, disk actions | Dell storage action set | drive/storage OEM actions, `Memory.UnlockUnit` adjacent pattern | P1 |
| `cimc_virtual_media_policy` | Insert/eject remote virtual media | `idrac_virtual_media` | Virtual media resources and related manager/system links | P0 |
| `cimc_internal_storage_policy` | Manage Cisco internal storage / FlexFlash behavior | No direct Dell peer | `/Managers/CIMC/Oem/CiscoInternalStorage` | P1 |

## Adapters And Connectivity

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_adapter_policy` | Configure VIC/adapter-level policy | No single Dell peer | `NetworkAdapter`, device functions, OEM helper code | P1 |
| `cimc_ethernet_interface_policy` | Configure ethernet interface settings | `idrac_network` subset | `EthernetInterface` | P1 |
| `cimc_fc_interface_policy` | Fibre Channel interface and FC boot settings | Dell partial storage/network overlap | FC-capable adapter/device resources | P2 |

## Diagnostics, Logs, And Support

| Module | Purpose | OpenManage parity | CIMC source / Redfish basis | Priority |
|---|---|---|---|---|
| `cimc_support_assist` | Tech-support bundle export | `idrac_support_assist` | OEM `BmcTechSupportExport` action | P0 |
| `cimc_diagnostics` | Run and monitor diagnostics | `idrac_diagnostics` | OEM diagnostics resources/actions | P1 |
| `cimc_log_service` | Clear/export/query logs with action support | `idrac_lifecycle_controller_logs` | `LogService` and log entry resources | P1 |
| `cimc_data_sanitization` | Data wipe/sanitization workflows | `idrac_system_erase` | DMTF actions plus OEM sanitization flows | P2 |

## Recommended First Release

Release 1 should cover the modules most likely to replace Dell OpenManage in real workflows:

1. `cimc_rest_api`
2. `cimc_task_info`
3. `cimc_server_profile_info`
4. `cimc_firmware`
5. `cimc_firmware_info`
6. `cimc_power_action`
7. `cimc_reset_action`
8. `cimc_bios_policy`
9. `cimc_boot_order_policy`
10. `cimc_local_user_policy`
11. `cimc_imc_access_policy`
12. `cimc_ntp_policy`
13. `cimc_syslog_policy`
14. `cimc_storage_policy`
15. `cimc_virtual_media_policy`
16. `cimc_event_subscription`
17. `cimc_certificate_management_policy`
18. `cimc_support_assist`

## Shared Module Utility Requirements

Every module should build on shared helpers for:

- authentication and session reuse
- URI discovery and resource lookup
- task monitor polling
- idempotent diff generation
- OEM capability detection
- reboot and readiness waits
- standard error mapping for Redfish and Cisco OEM messages

## Test Strategy

Use three test layers, based on what exists in `qali`:

1. Contract tests
   - module argspec
   - idempotency
   - payload generation

2. Resource/schema tests
   - validate returned resources against DMTF schema
   - validate Cisco OEM resources against OEM schema
   - mirror the approach in `schema_validate_bmc.py`

3. Behavioral tests
   - wait for BMC readiness
   - wait for BIOS POST completion
   - verify task completion after firmware/reset/install flows
   - mirror helpers like `waitForBmcReady` and `waitForBiosPostToComplete`

## Mapping Notes

- Standard Redfish should own the base contract whenever CIMC already exposes a DMTF resource.
- Cisco OEM should be exposed directly when it represents unique platform behavior, not hidden behind vague generic params.
- If a module would otherwise require an opaque payload blob, split it into a dedicated module unless the use case is truly escape-hatch territory.
