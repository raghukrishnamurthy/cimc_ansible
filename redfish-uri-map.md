# Redfish URI Map

Source dump: `/tmp/output4.txt`

Base endpoint:

```text
https://172.24.169.72
```

Use the URI paths below with the base endpoint.

## Hardware Inventory

| Area | URI |
| --- | --- |
| Chassis collection | `/redfish/v1/Chassis` |
| Main chassis | `/redfish/v1/Chassis/1` |
| Main chassis FRU/assembly | `/redfish/v1/Chassis/1/Assembly` |
| Main chassis assembly items | `/redfish/v1/Chassis/1/Assembly#/Assemblies/{0..2}` |
| Computer system | `/redfish/v1/Systems/1` |
| Processors collection | `/redfish/v1/Systems/1/Processors` |
| CPU inventory | `/redfish/v1/Systems/1/Processors/{1..2}` |
| CPU environment metrics | `/redfish/v1/Systems/1/Processors/{1..2}/EnvironmentMetrics` |
| CPU processor metrics | `/redfish/v1/Systems/1/Processors/{1..2}/ProcessorMetrics` |
| Memory collection | `/redfish/v1/Systems/1/Memory` |
| DIMM inventory | `/redfish/v1/Systems/1/Memory/{1..24}` |
| DIMM metrics | `/redfish/v1/Systems/1/Memory/{1..24}/MemoryMetrics` |
| DIMM environment metrics | `/redfish/v1/Systems/1/Memory/{1..24}/EnvironmentMetrics` |
| Sensors collection | `/redfish/v1/Chassis/1/Sensors` |
| Power subsystem | `/redfish/v1/Chassis/1/PowerSubsystem` |
| Power supplies | `/redfish/v1/Chassis/1/PowerSubsystem/PowerSupplies/{1..4}` |
| Power supply metrics | `/redfish/v1/Chassis/1/PowerSubsystem/PowerSupplies/{1..4}/Metrics` |
| Thermal subsystem | `/redfish/v1/Chassis/1/ThermalSubsystem` |
| Fans | `/redfish/v1/Chassis/1/ThermalSubsystem/Fans` |
| Fan resources | `/redfish/v1/Chassis/1/ThermalSubsystem/Fans/RearFanRPM`, `/redfish/v1/Chassis/1/ThermalSubsystem/Fans/PS1-4FanRPM` |
| Thermal metrics | `/redfish/v1/Chassis/1/ThermalSubsystem/ThermalMetrics` |
| PCIe devices | `/redfish/v1/Chassis/1/PCIeDevices` |
| NIC PCIe devices | `/redfish/v1/Chassis/1/PCIeDevices/NIC{1..3}` |
| NIC PCIe functions | `/redfish/v1/Chassis/1/PCIeDevices/NIC{1..3}/PCIeFunctions/{1..2}` |
| PCIe slots | `/redfish/v1/Chassis/1/PCIeSlots` |
| Trusted components | `/redfish/v1/Chassis/1/TrustedComponents` |
| Controls | `/redfish/v1/Chassis/1/Controls` |
| CPU power limit control | `/redfish/v1/Chassis/1/Controls/CPU_PowerLimit` |

## HGX / GPU Inventory

| Area | URI |
| --- | --- |
| HGX BMC chassis | `/redfish/v1/Chassis/HGX_BMC_0` |
| HGX chassis | `/redfish/v1/Chassis/HGX_Chassis_0` |
| HGX GPU chassis | `/redfish/v1/Chassis/HGX_GPU_{0..7}` |
| HGX GPU SXM inventory | `/redfish/v1/Chassis/HGX_GPU_SXM_{1..8}` |
| HGX baseboard processors | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}` |
| GPU environment metrics | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/EnvironmentMetrics` |
| GPU processor metrics | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/ProcessorMetrics` |
| GPU memory metrics | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/MemorySummary/MemoryMetrics` |
| GPU NVLink ports | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/Ports/NVLink_{0..17}` |
| GPU PCIe port | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/Ports/PCIe_0` |
| GPU NVLink port metrics | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/Ports/NVLink_{0..17}/Metrics` |
| GPU PCIe port metrics | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/Ports/PCIe_0/Metrics` |
| GPU OEM telemetry | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/Oem/Nvidia/*` |
| NVSwitch chassis | `/redfish/v1/Chassis/HGX_NVSwitch_{0..1}` |
| NVSwitch thermal metrics | `/redfish/v1/Chassis/HGX_NVSwitch_{0..1}/ThermalSubsystem/ThermalMetrics` |
| HGX OSFP board | `/redfish/v1/Chassis/HGX_OSFP_Board_0` |

## Firmware Inventory

The dump exposes firmware inventory links, but does not include the full `/redfish/v1/UpdateService` resource body. Query the UpdateService root separately to confirm supported update actions.

| Area | URI |
| --- | --- |
| BIOS firmware | `/redfish/v1/UpdateService/FirmwareInventory/BIOS` |
| Golden BIOS firmware | `/redfish/v1/UpdateService/FirmwareInventory/Golden_BIOS` |
| Backup BIOS firmware | `/redfish/v1/UpdateService/FirmwareInventory/Backup_BIOS` |
| HGX BMC firmware | `/redfish/v1/UpdateService/FirmwareInventory/HGX_FW_BMC_0` |
| Update service to validate | `/redfish/v1/UpdateService` |
| Firmware inventory collection to validate | `/redfish/v1/UpdateService/FirmwareInventory` |
| Software inventory collection to validate | `/redfish/v1/UpdateService/SoftwareInventory` |

## Storage

| Area | URI |
| --- | --- |
| Storage collection | `/redfish/v1/Systems/1/Storage` |
| HA RAID storage | `/redfish/v1/Systems/1/Storage/HA-RAID` |
| HA RAID controllers | `/redfish/v1/Systems/1/Storage/HA-RAID/Controllers` |
| HA RAID controller | `/redfish/v1/Systems/1/Storage/HA-RAID/Controllers/1` |
| HA RAID storage controller object | `/redfish/v1/Systems/1/Storage/HA-RAID#/StorageControllers/0` |
| HA RAID volumes | `/redfish/v1/Systems/1/Storage/HA-RAID/Volumes` |
| HA RAID volume resources | `/redfish/v1/Systems/1/Storage/HA-RAID/Volumes/Controller.0.Volume.{0..1}` |
| HA RAID enclosure | `/redfish/v1/Chassis/HA-RAID.0.StorageEnclosure.0` |
| HA RAID drives | `/redfish/v1/Chassis/HA-RAID.0.StorageEnclosure.0/Drives/Disk.Bay.{0..1}` |
| NVMe storage | `/redfish/v1/Systems/1/Storage/NVMeSSD` |
| NVMe backplanes | `/redfish/v1/Chassis/NVMeSSD.{0..1}.Group.0.StorageBackplane` |
| NVMe drive collections | `/redfish/v1/Chassis/NVMeSSD.{0..1}.Group.0.StorageBackplane/Drives` |
| NVMe drives | `/redfish/v1/Chassis/NVMeSSD.{0..1}.Group.0.StorageBackplane/Drives/Disk.Bay.{0..3}` |

## Network

| Area | URI |
| --- | --- |
| System Ethernet interfaces | `/redfish/v1/Systems/1/EthernetInterfaces` |
| Host Ethernet interfaces | `/redfish/v1/Systems/1/EthernetInterfaces/{1..6}` |
| Manager Ethernet interface | `/redfish/v1/Systems/1/EthernetInterfaces/ToManager` |
| VLAN collections | `/redfish/v1/Systems/1/EthernetInterfaces/{1..4}/VLANs` |
| VLAN resources | `/redfish/v1/Systems/1/EthernetInterfaces/{1..4}/VLANs/1` |
| System network interfaces | `/redfish/v1/Systems/1/NetworkInterfaces` |
| System network interface | `/redfish/v1/Systems/1/NetworkInterfaces/1` |
| System network device functions | `/redfish/v1/Systems/1/NetworkInterfaces/1/NetworkDeviceFunctions` |
| System network ports | `/redfish/v1/Systems/1/NetworkInterfaces/1/Ports` |
| Chassis network adapters | `/redfish/v1/Chassis/1/NetworkAdapters` |
| Chassis network adapter inventory | `/redfish/v1/Chassis/1/NetworkAdapters/{1..3}` |
| Chassis adapter ports | `/redfish/v1/Chassis/1/NetworkAdapters/{1..3}/Ports/{1..2}` |
| Chassis adapter device functions | `/redfish/v1/Chassis/1/NetworkAdapters/{1..3}/NetworkDeviceFunctions/{1..2}` |
| SmartNIC 1 adapter | `/redfish/v1/Chassis/SmartNIC_1/NetworkAdapters/1` |
| SmartNIC 1 ports | `/redfish/v1/Chassis/SmartNIC_1/NetworkAdapters/1/Ports/{1..2}` |
| SmartNIC 2 adapter | `/redfish/v1/Chassis/SmartNIC_2/NetworkAdapters/1` |
| SmartNIC 2 ports | `/redfish/v1/Chassis/SmartNIC_2/NetworkAdapters/1/Ports/{1..2}` |
| HGX ConnectX chassis | `/redfish/v1/Chassis/HGX_ConnectX_{0..7}` |
| HGX ConnectX adapters | `/redfish/v1/Chassis/HGX_ConnectX_{0..7}/NetworkAdapters/ConnectX_NIC_{0..7}` |
| HGX ConnectX ports | `/redfish/v1/Chassis/HGX_ConnectX_{0..7}/NetworkAdapters/ConnectX_NIC_{0..7}/Ports/Port_0` |
| HGX ConnectX port metrics | `/redfish/v1/Chassis/HGX_ConnectX_{0..7}/NetworkAdapters/ConnectX_NIC_{0..7}/Ports/Port_0/Metrics` |
| NVLink fabric | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0` |
| NVLink switches | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_{0..1}` |
| NVLink switch metrics | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_{0..1}/SwitchMetrics` |
| NVLink switch ports | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_{0..1}/Ports/NVLink_{0..71}` |
| NVLink switch port metrics | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_{0..1}/Ports/NVLink_{0..71}/Metrics` |
| NVLink management port | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_{0..1}/Ports/NVLinkManagement_0` |
| NVLink interswitch port | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_{0..1}/Ports/InterswitchPort_0` |

## Liquid Cooling / Leak Detection

| Area | URI |
| --- | --- |
| Liquid leak sensor | `/redfish/v1/Chassis/1/Sensors/LiquidLeak` |
| Leak detector collection | `/redfish/v1/Chassis/1/LeakDetectors` |
| CPU cold plate leak detector | `/redfish/v1/Chassis/1/LeakDetectors/CPU_Coldplate` |
| CPU tray/tube leak detector | `/redfish/v1/Chassis/1/LeakDetectors/CPU_Tray_In_Out_Tubes` |
| Memory cold plate leak detector | `/redfish/v1/Chassis/1/LeakDetectors/MEM_Coldplate` |
| GPU group 1 cold plate leak detector | `/redfish/v1/Chassis/1/LeakDetectors/GPU_Group1_Coldplate` |
| GPU group 2 cold plate leak detector | `/redfish/v1/Chassis/1/LeakDetectors/GPU_Group2_Coldplate` |
| Leak detection thermal view | `/redfish/v1/Chassis/1/ThermalSubsystem/LeakDetection` |
| Chassis environment metrics | `/redfish/v1/Chassis/1/EnvironmentMetrics` |

## OEM / Action URIs

### System, BIOS, and Secure Boot

| Action | Target URI |
| --- | --- |
| Computer system reset | `/redfish/v1/Systems/1/Actions/ComputerSystem.Reset` |
| OEM system reset | `/redfish/v1/Systems/1/Actions/Oem/OemSystemExtensions.Reset` |
| System decommission | `/redfish/v1/Systems/1/Actions/ComputerSystem.Decommission` |
| BIOS reset | `/redfish/v1/Systems/1/Bios/Actions/Bios.ResetBios` |
| BIOS password change | `/redfish/v1/Systems/1/Bios/Actions/Bios.ChangePassword` |
| Secure Boot reset keys | `/redfish/v1/Systems/1/SecureBoot/Actions/SecureBoot.ResetKeys` |

### Storage Actions

| Action | Target URI |
| --- | --- |
| HA RAID save | `/redfish/v1/Systems/1/Storage/HA-RAID/Actions/Oem/SmcHARAIDController.Save` |
| HA RAID create volume | `/redfish/v1/Systems/1/Storage/HA-RAID/Actions/Oem/SmcStorage.CreateVolume` |
| HA RAID clear volumes | `/redfish/v1/Systems/1/Storage/HA-RAID/Actions/Oem/SmcStorage.ClearVolumes` |
| HA RAID volume indicate | `/redfish/v1/Systems/1/Storage/HA-RAID/Volumes/Controller.0.Volume.{0..1}/Actions/Oem/SmcVolume.Indicate` |
| HA RAID volume delete | `/redfish/v1/Systems/1/Storage/HA-RAID/Volumes/Controller.0.Volume.{0..1}/Actions/Oem/SmcVolume.Delete` |
| SAS drive secure erase | `/redfish/v1/Chassis/HA-RAID.0.StorageEnclosure.0/Drives/Disk.Bay.{0..1}/Actions/Drive.SecureErase` |
| SAS drive make unconfigured good | `/redfish/v1/Chassis/HA-RAID.0.StorageEnclosure.0/Drives/Disk.Bay.{0..1}/Actions/Oem/SupermicroDrive.MakeUnConfigGood` |
| NVMe drive secure erase | `/redfish/v1/Chassis/NVMeSSD.{0..1}.Group.0.StorageBackplane/Drives/Disk.Bay.{0..3}/Actions/Drive.SecureErase` |
| NVMe drive eject | `/redfish/v1/Chassis/NVMeSSD.{0..1}.Group.0.StorageBackplane/Drives/Disk.Bay.{0..3}/Actions/Oem/OemDrive.Eject` |

### Network / Fabric Actions

| Action | Target URI |
| --- | --- |
| ConnectX adapter reset | `/redfish/v1/Chassis/HGX_ConnectX_{0..7}/NetworkAdapters/ConnectX_NIC_{0..7}/Actions/NetworkAdapter.Reset` |
| NVLink management NIC reset | `/redfish/v1/Chassis/HGX_NVLinkManagementNIC_0/NetworkAdapters/NVLinkManagementNIC_0/Actions/NetworkAdapter.Reset` |
| NVSwitch reset | `/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_{0..1}/Actions/Switch.Reset` |
| GPU PCIe clear counters | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/Ports/PCIe_0/Metrics/Actions/Oem/NvidiaPortMetrics.ClearPCIeCounters` |
| GPU PCIe clear AER errors | `/redfish/v1/Chassis/HGX_GPU_{0..7}/PCIeDevices/GPU_{0..7}/Actions/Oem/NvidiaPCIeDevice.ClearAERErrorStatus` |

### GPU / HGX OEM Actions

| Action | Target URI |
| --- | --- |
| GPU clock limit reset to defaults | `/redfish/v1/Chassis/HGX_GPU_{0..7}/Controls/ClockLimit_0/Actions/Control.ResetToDefaults` |
| GPU clear OOB set point | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/EnvironmentMetrics/Actions/Oem/NvidiaEnvironmentMetrics.ClearOOBSetPoint` |
| GPU reset EDPp | `/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_{0..7}/EnvironmentMetrics/Actions/Oem/NvidiaEnvironmentMetrics.ResetEDPp` |
| HGX chassis clear OOB set point | `/redfish/v1/Chassis/HGX_Chassis_0/EnvironmentMetrics/Actions/Oem/NvidiaEnvironmentMetrics.ClearOOBSetPoint` |
| RoT irreversible config | `/redfish/v1/Chassis/HGX_ERoT_*/Actions/Oem/NvidiaRoTChassis.SetIrreversibleConfig` |
| IRoT irreversible config | `/redfish/v1/Chassis/HGX_IRoT_*/Actions/Oem/NvidiaRoTChassis.SetIrreversibleConfig` |

### Manager and Virtual Media Actions

| Action | Target URI |
| --- | --- |
| Virtual media insert | `/redfish/v1/Managers/1/VirtualMedia/VirtualMedia{1..3}/Actions/VirtualMedia.InsertMedia` |
| Virtual media eject | `/redfish/v1/Managers/1/VirtualMedia/VirtualMedia{1..3}/Actions/VirtualMedia.EjectMedia` |
| HGX manager reset | `/redfish/v1/Managers/HGX_BMC_0/Actions/Manager.Reset` |
| HGX manager reset to defaults | `/redfish/v1/Managers/HGX_BMC_0/Actions/Manager.ResetToDefaults` |
| NVIDIA manager NSM raw command | `/redfish/v1/Managers/HGX_BMC_0/Actions/Oem/NvidiaManager.NSMRawCommand` |
| NVIDIA manager OEM reset to defaults | `/redfish/v1/Managers/HGX_BMC_0/Actions/Oem/NvidiaManager.ResetToDefaults` |
| NVIDIA manager software error injection | `/redfish/v1/Managers/HGX_BMC_0/Actions/Oem/NvidiaManager.SWErrorInjection` |
| eMMC secure erase | `/redfish/v1/Managers/HGX_BMC_0/Actions/Oem/eMMC.SecureErase` |

## Slide-Ready Summary

| Pillar | Primary URIs |
| --- | --- |
| Hardware inventory | `/redfish/v1/Systems/1`, `/redfish/v1/Systems/1/Processors`, `/redfish/v1/Systems/1/Memory`, `/redfish/v1/Chassis/1`, `/redfish/v1/Chassis/1/PCIeDevices`, `/redfish/v1/Chassis/1/Sensors` |
| Firmware inventory | `/redfish/v1/UpdateService/FirmwareInventory/BIOS`, `/redfish/v1/UpdateService/FirmwareInventory/Golden_BIOS`, `/redfish/v1/UpdateService/FirmwareInventory/Backup_BIOS`, `/redfish/v1/UpdateService/FirmwareInventory/HGX_FW_BMC_0` |
| Storage | `/redfish/v1/Systems/1/Storage`, `/redfish/v1/Systems/1/Storage/HA-RAID`, `/redfish/v1/Systems/1/Storage/NVMeSSD`, `/redfish/v1/Chassis/NVMeSSD.{0..1}.Group.0.StorageBackplane/Drives` |
| Network | `/redfish/v1/Systems/1/EthernetInterfaces`, `/redfish/v1/Chassis/1/NetworkAdapters`, `/redfish/v1/Chassis/HGX_ConnectX_{0..7}/NetworkAdapters`, `/redfish/v1/Fabrics/HGX_NVLinkFabric_0` |
| Liquid cooling | `/redfish/v1/Chassis/1/LeakDetectors`, `/redfish/v1/Chassis/1/Sensors/LiquidLeak`, `/redfish/v1/Chassis/1/ThermalSubsystem/LeakDetection`, `/redfish/v1/Chassis/1/EnvironmentMetrics` |
| OEM actions | `/redfish/v1/Systems/1/Actions/*`, `/redfish/v1/Systems/1/Storage/HA-RAID/Actions/Oem/*`, `/redfish/v1/Chassis/HGX_*/Actions/Oem/*`, `/redfish/v1/Managers/HGX_BMC_0/Actions/Oem/*` |
