import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "/Users/rkrishn2/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const projectRoot = "/Users/rkrishn2/Documents/New project 7";
const sourcePath = "/tmp/output4.txt";
const outputDir = path.join(projectRoot, "outputs");
const scratchRoot = path.join(
  "/private/tmp",
  "redfish-uri-deck-build",
  "redfish-management-analysis"
);
const tmpDir = path.join(scratchRoot, "tmp");
const previewDir = path.join(tmpDir, "preview");
const layoutDir = path.join(tmpDir, "layout");
const qaDir = path.join(tmpDir, "qa");
const baseUrl = "https://172.24.169.72";

await fs.mkdir(outputDir, { recursive: true });
await fs.mkdir(previewDir, { recursive: true });
await fs.mkdir(layoutDir, { recursive: true });
await fs.mkdir(qaDir, { recursive: true });

const raw = await fs.readFile(sourcePath, "utf8");
const lines = raw.split(/\r?\n/);
const systemModel = "AS-4126GS-NB3RT-LCC";
const observedSystemModel = "AS -4126GS-NB3RT-LCC";
const chassisPid = "CSE-GP405LTS-R000NP";
const chassisModel = "MBD-H14DSG-OM";
const authorName = "Raghu Krishnamurhty";

const fetched = [];
for (let i = 0; i < lines.length; i++) {
  const match = lines[i].match(
    /^URL: (https:\/\/172\.24\.169\.72(\/redfish\/v1\/\S*))/
  );
  if (match) {
    fetched.push({ line: i + 1, uri: match[2], url: match[1] });
  }
}

const allUriSet = new Set();
for (const match of raw.matchAll(/\/redfish\/v1[^"\s]+/g)) {
  allUriSet.add(match[0].replace(/[),;]+$/g, ""));
}
const allUris = Array.from(allUriSet).sort();
const actionUris = allUris.filter((uri) => uri.includes("/Actions/")).sort();

function area(uri) {
  if (uri.includes("/Actions/")) return "Action Target";
  if (isMetricUri(uri)) return "Metrics / Telemetry";
  if (
    uri.includes("/PowerSubsystem") ||
    uri.includes("/PowerSupplies") ||
    uri.includes("/ThermalSubsystem/Fans") ||
    uri.includes("/ThermalSubsystem/ThermalMetrics") ||
    uri === "/redfish/v1/Chassis/1/ThermalSubsystem" ||
    uri === "/redfish/v1/Chassis/1/EnvironmentMetrics" ||
    uri === "/redfish/v1/Chassis/HGX_Chassis_0/EnvironmentMetrics"
  )
    return "Power / Cooling Inventory";
  if (
    uri.includes("/Storage") ||
    uri.includes("/Drives") ||
    uri.includes("HA-RAID") ||
    uri.includes("NVMeSSD")
  )
    return "Storage Management";
  if (
    uri.includes("/Systems/1/Bios") ||
    uri.includes("/SecureBoot") ||
    uri.includes("/Boot/") ||
    uri.includes("/BootOptions") ||
    uri.includes("FixedBootOrder")
  )
    return "BIOS Management";
  if (uri.includes("/UpdateService") || uri.includes("FirmwareInventory"))
    return "Firmware / Update";
  if (uri.includes("/VirtualMedia") || uri.includes("/SessionService"))
    return "Sessions / KVM / Virtual Media";
  if (uri.includes("/LogServices") || uri.includes("/ManagerDiagnosticData"))
    return "Logs / Diagnostics";
  if (
    uri.includes("/EthernetInterfaces") ||
    uri.includes("/NetworkInterfaces") ||
    uri.includes("/NetworkAdapters") ||
    uri.includes("/Fabrics/") ||
    uri.includes("ConnectX") ||
    uri.includes("SmartNIC") ||
    uri.includes("NVLink")
  )
    return "Network Management";
  if (
    uri.includes("/NetworkProtocol") ||
    uri.includes("/LogServices") ||
    uri.includes("/ManagerDiagnosticData") ||
    uri.includes("/VirtualMedia")
  )
    return "Platform Services";
  if (
    uri.includes("/LeakDetectors") ||
    uri.includes("LiquidLeak") ||
    uri.includes("/ThermalSubsystem/LeakDetection")
  )
    return "Liquid Cooling";
  if (uri.includes("/Managers/")) return "Manager Control";
  if (
    uri.includes("/Systems/1") ||
    uri.includes("/Chassis/1") ||
    uri.includes("/Processors") ||
    uri.includes("/Memory") ||
    uri.includes("/Sensors") ||
    uri.includes("/PowerSubsystem") ||
    uri.includes("/ThermalSubsystem") ||
    uri.includes("/PCIe") ||
    uri.includes("/Assembly")
  )
    return "Hardware Inventory";
  if (uri.includes("/Chassis/HGX_") || uri.includes("/Systems/HGX_"))
    return "HGX / GPU";
  return "Other Redfish Reference";
}

function contains(pattern) {
  return raw.includes(pattern);
}

const areaCounts = new Map();
for (const uri of allUris) {
  const key = area(uri);
  areaCounts.set(key, (areaCounts.get(key) || 0) + 1);
}
const sortedAreaCounts = Array.from(areaCounts.entries()).sort(
  (a, b) => b[1] - a[1]
);

const allReferencedPath = path.join(outputDir, "redfish-all-referenced-uris.tsv");
const allFetchedPath = path.join(outputDir, "redfish-all-fetched-uris.tsv");
const actionsPath = path.join(outputDir, "redfish-all-action-uris.tsv");
const areaCountsPath = path.join(outputDir, "redfish-uri-area-counts.tsv");
const managementKeyPath = path.join(outputDir, "redfish-management-key-uris.tsv");
const metricsPath = path.join(outputDir, "redfish-metrics-uris.tsv");
const inbandBiosPath = path.join(
  outputDir,
  "redfish-inband-bios-registry-uris.tsv"
);

function isMetricUri(uri) {
  return uri.includes("Metrics");
}

function metricGroup(uri) {
  if (uri.includes("/Systems/1/Processors/"))
    return "CPU processor/environment metrics";
  if (uri.includes("/Systems/1/Memory/"))
    return "DIMM memory/environment metrics";
  if (uri.includes("/Chassis/1/PowerSubsystem/PowerSupplies/"))
    return "Chassis PSU metrics";
  if (uri.includes("/Chassis/1/ThermalSubsystem/ThermalMetrics"))
    return "Chassis thermal metrics";
  if (uri.includes("/Chassis/1/EnvironmentMetrics"))
    return "Chassis environment metrics";
  if (uri.includes("/Systems/HGX_Baseboard_0/Processors/GPU_"))
    return "HGX GPU processor/port metrics";
  if (uri.includes("/Chassis/HGX_ConnectX_"))
    return "HGX ConnectX port metrics";
  if (uri.includes("/Fabrics/HGX_NVLinkFabric_0"))
    return "NVLink fabric switch port metrics";
  if (uri.includes("/Chassis/HGX_"))
    return "HGX chassis/component environment/thermal metrics";
  return "Other metrics";
}

const metricsFetched = fetched
  .filter((row) => isMetricUri(row.uri))
  .map((row) => ({ ...row, group: metricGroup(row.uri) }));
const metricGroupCounts = Array.from(
  metricsFetched.reduce((map, row) => {
    map.set(row.group, (map.get(row.group) || 0) + 1);
    return map;
  }, new Map())
).sort((a, b) => b[1] - a[1]);
const metricCountByGroup = new Map(metricGroupCounts);

const inbandBiosRows = [
  [
    "In-band NIC",
    "Host-to-manager Ethernet",
    "/redfish/v1/Systems/1/EthernetInterfaces/ToManager",
    "Fetched; Host Ethernet Interface, LinkUp, 100 Mbps, MTU 1500, static 169.254.3.1/24, Supermicro USBConnection RNDIS",
  ],
  [
    "In-band NIC",
    "Referenced manager host interface",
    "/redfish/v1/Managers/1/HostInterfaces/1",
    "Referenced from ToManager Links.HostInterface; not fetched as a standalone resource in the dump",
  ],
  [
    "In-band NIC",
    "System IPMI host interface",
    "/redfish/v1/Systems/1",
    "ComputerSystem property IPMIHostInterface.ServiceEnabled is true",
  ],
  [
    "Network",
    "System Ethernet collection",
    "/redfish/v1/Systems/1/EthernetInterfaces",
    "Seven members: AOC LAN 1..6 plus ToManager",
  ],
  [
    "Network",
    "System network interface",
    "/redfish/v1/Systems/1/NetworkInterfaces/1",
    "Links to /redfish/v1/Chassis/1/NetworkAdapters/1 and exposes ports plus network device functions",
  ],
  [
    "Network",
    "SmartNIC 1",
    "/redfish/v1/Chassis/SmartNIC_1/NetworkAdapters/1",
    "SmartNIC network adapter with ports, network device functions, and temperature sensors",
  ],
  [
    "Network",
    "SmartNIC 2",
    "/redfish/v1/Chassis/SmartNIC_2/NetworkAdapters/1",
    "SmartNIC network adapter with ports, network device functions, and temperature sensors",
  ],
  [
    "BIOS Registry",
    "Current BIOS settings",
    "/redfish/v1/Systems/1/Bios",
    "Fetched; AttributeRegistry is BiosAttributeRegistry.v1_0_0",
  ],
  [
    "BIOS Registry",
    "BIOS SettingsObject",
    "/redfish/v1/Systems/1/Bios/SD",
    "Referenced by @Redfish.Settings.SettingsObject; not fetched in the dump",
  ],
  [
    "BIOS Registry",
    "BIOS ChangePassword ActionInfo",
    "/redfish/v1/Systems/1/Bios/ChangePasswordActionInfo",
    "Referenced by Bios.ChangePassword; not fetched in the dump",
  ],
  [
    "BIOS Registry",
    "Registry document",
    "/redfish/v1/Registries/BiosAttributeRegistry.v1_0_0",
    "Not observed or fetched; registry handling needs an explicit follow-up query to /redfish/v1/Registries if supported",
  ],
];

await fs.writeFile(
  allFetchedPath,
  ["Line\tURI\tFull URL"]
    .concat(fetched.map((row) => `${row.line}\t${row.uri}\t${row.url}`))
    .join("\n") + "\n"
);
await fs.writeFile(
  allReferencedPath,
  ["Area\tURI\tFull URL"]
    .concat(allUris.map((uri) => `${area(uri)}\t${uri}\t${baseUrl}${uri}`))
    .join("\n") + "\n"
);
await fs.writeFile(
  actionsPath,
  ["Area\tURI\tFull URL"]
    .concat(actionUris.map((uri) => `${area(uri)}\t${uri}\t${baseUrl}${uri}`))
    .join("\n") + "\n"
);
await fs.writeFile(
  areaCountsPath,
  ["Area\tUnique URI Count"]
    .concat(sortedAreaCounts.map(([name, count]) => `${name}\t${count}`))
    .join("\n") + "\n"
);
await fs.writeFile(
  metricsPath,
  ["Group\tLine\tURI\tFull URL"]
    .concat(
      metricsFetched.map(
        (row) => `${row.group}\t${row.line}\t${row.uri}\t${row.url}`
      )
    )
    .join("\n") + "\n"
);
await fs.writeFile(
  inbandBiosPath,
  ["Area\tCapability\tURI\tNotes"]
    .concat(inbandBiosRows.map((row) => row.join("\t")))
    .join("\n") + "\n"
);

const keyRows = [
  [
    "Inventory Coverage",
    "Chassis",
    "/redfish/v1/Chassis/1",
    "Primary chassis inventory, model, PID, assembly, power, thermal, sensors",
  ],
  [
    "Inventory Coverage",
    "Fans",
    "/redfish/v1/Chassis/1/ThermalSubsystem/Fans",
    "RearFanRPM and PS1-4FanRPM fan resources",
  ],
  [
    "Inventory Coverage",
    "PSU inventory",
    "/redfish/v1/Chassis/1/PowerSubsystem/PowerSupplies",
    "Four AC PSUs with metrics and assembly resources",
  ],
  [
    "Inventory Coverage",
    "Network adapters",
    "/redfish/v1/Chassis/1/NetworkAdapters",
    "Chassis adapters, SmartNICs, HGX ConnectX adapters, ports, and functions",
  ],
  [
    "Inventory Coverage",
    "Storage disks",
    "/redfish/v1/Systems/1/Storage",
    "HA-RAID and NVMeSSD storage with SAS/NVMe drive resources",
  ],
  [
    "Inventory Coverage",
    "PCIe devices",
    "/redfish/v1/Chassis/1/PCIeDevices",
    "NIC PCIe devices, PCIe functions, and PCIe slots",
  ],
  [
    "Inventory Coverage",
    "CDU context",
    "/redfish/v1/Chassis/1/ThermalSubsystem/LeakDetection",
    "CDU appears as leak detector group context; no standalone CDU resource observed",
  ],
  [
    "Storage Management",
    "Storage root",
    "/redfish/v1/Systems/1/Storage",
    "Storage collection with HA-RAID and NVMeSSD members",
  ],
  [
    "Storage Management",
    "HA-RAID",
    "/redfish/v1/Systems/1/Storage/HA-RAID",
    "External RAID storage system with controller, drives, volumes, and OEM actions",
  ],
  [
    "Storage Management",
    "HA-RAID actions",
    "/redfish/v1/Systems/1/Storage/HA-RAID/Actions/Oem/SmcStorage.CreateVolume",
    "Create volume action; related actions include ClearVolumes and HARAIDController.Save",
  ],
  [
    "Storage Management",
    "NVMe drive",
    "/redfish/v1/Chassis/NVMeSSD.0.Group.0.StorageBackplane/Drives/Disk.Bay.0",
    "NVMe drive inventory; drive actions include SecureErase and OemDrive.Eject",
  ],
  [
    "BIOS Management",
    "BIOS current settings",
    "/redfish/v1/Systems/1/Bios",
    "BIOS attributes, boot policy fields, ResetBios, and ChangePassword actions",
  ],
  [
    "BIOS Management",
    "BIOS attribute registry",
    "/redfish/v1/Systems/1/Bios",
    "AttributeRegistry is BiosAttributeRegistry.v1_0_0; registry document itself was not fetched",
  ],
  [
    "BIOS Management",
    "BIOS pending settings object",
    "/redfish/v1/Systems/1/Bios/SD",
    "Referenced by @Redfish.Settings.SettingsObject; not fetched in this capture",
  ],
  [
    "BIOS Management",
    "Secure Boot",
    "/redfish/v1/Systems/1/SecureBoot",
    "Secure Boot state and ResetKeys action",
  ],
  [
    "BIOS Management",
    "Fixed boot order",
    "/redfish/v1/Systems/1/Oem/Supermicro/FixedBootOrder",
    "OEM fixed boot order reference",
  ],
  [
    "Network Management",
    "System Ethernet",
    "/redfish/v1/Systems/1/EthernetInterfaces",
    "Host Ethernet interface collection",
  ],
  [
    "Network Management",
    "In-band ToManager NIC",
    "/redfish/v1/Systems/1/EthernetInterfaces/ToManager",
    "Host Ethernet Interface over USB RNDIS, static 169.254.3.1/24, links to Manager HostInterfaces/1",
  ],
  [
    "Network Management",
    "Manager HostInterface reference",
    "/redfish/v1/Managers/1/HostInterfaces/1",
    "Referenced by ToManager but not fetched as a standalone resource",
  ],
  [
    "Network Management",
    "Chassis adapters",
    "/redfish/v1/Chassis/1/NetworkAdapters",
    "Physical network adapter collection with ports and network device functions",
  ],
  [
    "Network Management",
    "HGX ConnectX",
    "/redfish/v1/Chassis/HGX_ConnectX_0/NetworkAdapters/ConnectX_NIC_0",
    "HGX ConnectX network adapter resource",
  ],
  [
    "Network Management",
    "NVLink fabric",
    "/redfish/v1/Fabrics/HGX_NVLinkFabric_0",
    "NVLink fabric with NVSwitch and port metrics",
  ],
  [
    "Firmware / Update",
    "BIOS firmware inventory",
    "/redfish/v1/UpdateService/FirmwareInventory/BIOS",
    "Firmware inventory reference for BIOS",
  ],
  [
    "Firmware / Update",
    "HGX BMC firmware inventory",
    "/redfish/v1/UpdateService/FirmwareInventory/HGX_FW_BMC_0",
    "Active software image for HGX BMC manager",
  ],
  [
    "Platform Services",
    "Manager network protocol",
    "/redfish/v1/Managers/HGX_BMC_0/NetworkProtocol",
    "HTTP, HTTPS, SSH, FQDN/HostName, and NVIDIA Rsyslog settings",
  ],
  [
    "Platform Services",
    "Manager Ethernet",
    "/redfish/v1/Managers/HGX_BMC_0/EthernetInterfaces/usb0",
    "DHCP, DNS, NTP flags, static address, name servers",
  ],
  [
    "Platform Services",
    "Virtual media",
    "/redfish/v1/Managers/1/VirtualMedia",
    "Virtual media devices with insert/eject actions",
  ],
  [
    "Sessions / KVM / Virtual Media",
    "Graphical KVM console",
    "/redfish/v1/Systems/1",
    "GraphicalConsole exposes KVMIP, port 5900, max 4 sessions",
  ],
  [
    "Sessions / KVM / Virtual Media",
    "Serial console",
    "/redfish/v1/Systems/1",
    "SerialConsole exposes SSH/IPMI console session settings",
  ],
  [
    "Sessions / KVM / Virtual Media",
    "Virtual media collection",
    "/redfish/v1/Managers/1/VirtualMedia",
    "Three virtual removable media members",
  ],
  [
    "Sessions / KVM / Virtual Media",
    "Virtual media insert",
    "/redfish/v1/Managers/1/VirtualMedia/VirtualMedia1/Actions/VirtualMedia.InsertMedia",
    "InsertMedia action, with ActionInfo per VirtualMedia member",
  ],
  [
    "Sessions / KVM / Virtual Media",
    "Virtual media eject",
    "/redfish/v1/Managers/1/VirtualMedia/VirtualMedia1/Actions/VirtualMedia.EjectMedia",
    "EjectMedia action per VirtualMedia member",
  ],
  [
    "Logs / Diagnostics",
    "System log services",
    "/redfish/v1/Systems/1/LogServices",
    "System LogServices link observed; collection was not expanded in the dump",
  ],
  [
    "Logs / Diagnostics",
    "Manager log services",
    "/redfish/v1/Managers/HGX_BMC_0/LogServices",
    "HGX BMC manager LogServices link observed",
  ],
  [
    "Logs / Diagnostics",
    "Manager diagnostic data",
    "/redfish/v1/Managers/HGX_BMC_0/ManagerDiagnosticData",
    "Fetched diagnostic data: memory, CPU, free storage, uptime",
  ],
  [
    "Logs / Diagnostics",
    "HGX component log services",
    "/redfish/v1/Chassis/HGX_Chassis_0/LogServices",
    "HGX chassis and component LogServices links exist across GPU, NVSwitch, ConnectX, SMA resources",
  ],
  [
    "Power / Cooling Inventory",
    "Chassis power subsystem",
    "/redfish/v1/Chassis/1/PowerSubsystem",
    "Chassis power capacity 26400 W, requested 2715 W, health OK",
  ],
  [
    "Power / Cooling Inventory",
    "Chassis PSU collection",
    "/redfish/v1/Chassis/1/PowerSubsystem/PowerSupplies",
    "Four AC PSUs; PWS-6K61G-2R; 6600 W each",
  ],
  [
    "Power / Cooling Inventory",
    "PSU metrics",
    "/redfish/v1/Chassis/1/PowerSubsystem/PowerSupplies/1/Metrics",
    "Input/output power, temperature, fan RPM, rail current and power",
  ],
  [
    "Power / Cooling Inventory",
    "Chassis thermal subsystem",
    "/redfish/v1/Chassis/1/ThermalSubsystem",
    "Fans, thermal metrics, and leak detection rollup",
  ],
  [
    "Power / Cooling Inventory",
    "Fan collection",
    "/redfish/v1/Chassis/1/ThermalSubsystem/Fans",
    "RearFanRPM and PS1-4FanRPM fan resources",
  ],
  [
    "Power / Cooling Inventory",
    "Thermal metrics",
    "/redfish/v1/Chassis/1/ThermalSubsystem/ThermalMetrics",
    "CPU, system, VRM, DIMM, HGX, NVLink, and adapter temperature readings",
  ],
  [
    "Power / Cooling Inventory",
    "HGX power subsystem",
    "/redfish/v1/Chassis/HGX_Chassis_0/PowerSubsystem",
    "HGX power supplies collection with HSCC and HSC DCRegulator resources",
  ],
  [
    "Power / Cooling Inventory",
    "HGX power regulators",
    "/redfish/v1/Chassis/HGX_Chassis_0/PowerSubsystem/PowerSupplies",
    "Seven DCRegulator members: HSCC_0..4 and HSC_0..1",
  ],
  [
    "Metrics / Telemetry",
    "All fetched metrics",
    "redfish-metrics-uris.tsv",
    `${metricsFetched.length} fetched metrics resources across CPU, DIMM, PSU, thermal, HGX GPU, ConnectX, and NVLink surfaces`,
  ],
  [
    "Metrics / Telemetry",
    "HGX GPU metrics",
    "/redfish/v1/Systems/HGX_Baseboard_0/Processors/GPU_0/ProcessorMetrics",
    "GPU processor, environment, NVLink port, and PCIe port metrics are broadly exposed",
  ],
  [
    "Metrics / Telemetry",
    "NVLink fabric metrics",
    "/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_0/Ports/NVLink_0/Metrics",
    "NVSwitch fabric port metrics are fetched across the fabric",
  ],
  [
    "Liquid Cooling",
    "Leak detectors",
    "/redfish/v1/Chassis/1/LeakDetectors",
    "CPU, memory, and GPU cold-plate leak detector collection",
  ],
  [
    "Liquid Cooling",
    "Liquid leak sensor",
    "/redfish/v1/Chassis/1/Sensors/LiquidLeak",
    "Liquid leak sensor resource referenced from chassis sensor inventory",
  ],
  [
    "Liquid Cooling",
    "Thermal leak detection view",
    "/redfish/v1/Chassis/1/ThermalSubsystem/LeakDetection",
    "Thermal subsystem leak detection status view",
  ],
];
await fs.writeFile(
  managementKeyPath,
  ["Area\tCapability\tURI\tNotes"]
    .concat(keyRows.map((row) => row.join("\t")))
    .join("\n") + "\n"
);

const sourceNotes = [
  "Source: Local Redfish dump",
  `Path: ${sourcePath}`,
  `Endpoint: ${baseUrl}`,
  `Author: ${authorName}`,
  `System model / part number: ${observedSystemModel}`,
  `PID / chassis part number: ${chassisPid}`,
  `Chassis model: ${chassisModel}`,
  `Fetched Redfish resources: ${fetched.length}`,
  `Unique referenced Redfish URI paths: ${allUris.length}`,
  `Unique action target URI paths: ${actionUris.length}`,
  "",
  "Management sections used in deck:",
  "- Inventory Coverage: chassis, fans, PSUs, network adapters, storage disks, PCIe devices, and CDU context",
  "- Storage Management",
  "- BIOS Management",
  "- Network Management",
  "- Firmware / Update",
  "- Platform Services: SMTP, Syslog, NTP, DNS",
  "- Sessions / KVM / Virtual Media",
  "- Logs / Diagnostics and technical support collection",
  "- Power, Fans, and Cooling Management",
  "- OEM / action controls",
  "- In-band NIC and BIOS Registry handling",
  "- Metrics / telemetry coverage",
  "",
  "Evidence notes:",
  "- SMTP was not observed in the captured dump.",
  "- Syslog is represented as Oem.Nvidia.Rsyslog under /redfish/v1/Managers/HGX_BMC_0/NetworkProtocol.",
  "- DNS/NTP settings appear on /redfish/v1/Managers/HGX_BMC_0/EthernetInterfaces/usb0 through DHCPv4/DHCPv6 UseDNSServers and UseNTPServers flags.",
  "- In-band host-to-manager networking is represented by /redfish/v1/Systems/1/EthernetInterfaces/ToManager. It is LinkUp at 100 Mbps, static 169.254.3.1/24, and uses Supermicro USBConnection RNDIS.",
  "- /redfish/v1/Managers/1/HostInterfaces/1 is referenced from ToManager but was not fetched as a standalone resource.",
  "- ManagerNetworkProtocol exposes HTTP, HTTPS, SSH, FQDN, HostName, and Rsyslog state.",
  "- Firmware inventory links are present, but the dump does not include the full /redfish/v1/UpdateService resource body.",
  `- Metrics resources fetched: ${metricsFetched.length}. Largest groups: ${metricGroupCounts
    .slice(0, 4)
    .map(([name, count]) => `${name} (${count})`)
    .join(", ")}.`,
  "- BIOS exposes AttributeRegistry BiosAttributeRegistry.v1_0_0. The registry document, BIOS SD settings object, and ChangePassword ActionInfo are referenced but not fetched in this dump.",
  "- Power inventory has four chassis AC PSUs, PWS-6K61G-2R, 6600 W each, with chassis PowerSubsystem CapacityWatts 26400 and RequestedWatts 2715.",
  "- HGX_Chassis_0 exposes seven DCRegulator power resources: HSCC_0..4 and HSC_0..1.",
  "- Fan inventory has RearFanRPM at 3700 RPM and PS1-4FanRPM at 5400 RPM. Chassis EnvironmentMetrics reports PowerWatts 3196.",
  "- No explicit PowerShelf or PowerShelves Redfish resource name was observed in /tmp/output4.txt.",
  "- CDU does not appear as a standalone Redfish inventory resource; it appears in the LeakDetection group name: Detectors under and around the CDU.",
  "- SessionService was not observed in the captured dump. KVM is exposed through GraphicalConsole on /redfish/v1/Systems/1 with KVMIP, port 5900, and max 4 sessions.",
  "- VirtualMedia has three members under /redfish/v1/Managers/1/VirtualMedia, each with InsertMedia and EjectMedia actions.",
  "- LogServices links are observed for System, Manager, HGX chassis, and many HGX components. The captured dump expands ManagerDiagnosticData but not LogServices entries.",
  "- Liquid cooling leak detection has five moisture detectors: CPU Coldplate OK, CPU Tray In/Out Tubes OK, MEM Coldplate Warning, GPU 1-4 Coldplate OK, and GPU 5-8 Coldplate OK.",
  "- LiquidLeak sensor reading is 0 with Health OK; leak detector resources show ReactionDelaySeconds 10, CriticalReactionType None, and Oem.Supermicro.LeakDetectionLockEnabled false.",
].join("\n");
await fs.writeFile(path.join(tmpDir, "source-notes.txt"), sourceNotes);

const slidePlan = [
  `Deck: ${systemModel} Redfish Analysis`,
  `Author: ${authorName}`,
  "Mode: create",
  "Slide size: 1280x720",
  "Palette: off-white background, dark ink, blue, teal, green, amber, red accents.",
  "Fonts: Aptos Display title, Aptos body.",
  "Slides:",
  "1. System Model Redfish Analysis overview",
  "2. Inventory coverage baseline",
  "3. Storage management analysis",
  "4. BIOS management analysis",
  "5. Network management analysis",
  "6. Firmware/update management analysis",
  "7. Platform services: SMTP, Syslog, NTP, DNS",
  "8. Sessions, KVM, and virtual media management",
  "9. Logs and technical support collection",
  "10. Power, fans, and cooling management",
  "11. OEM controls and exact URI deliverables",
  "12. In-band NIC and BIOS Registry handling",
  "13. Metrics coverage and collection URIs",
].join("\n");
await fs.writeFile(path.join(tmpDir, "slide-plan.txt"), slidePlan);

const pptxPath = path.join(outputDir, "as-4126gs-nb3rt-lcc-redfish-analysis.pptx");

const p = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const C = {
  bg: "#F7F9FB",
  ink: "#15202B",
  muted: "#52616B",
  blue: "#0B73B7",
  teal: "#0F8B8D",
  green: "#18A058",
  amber: "#D9822B",
  red: "#B42318",
  line: "#D8E1E8",
  white: "#FFFFFF",
  paleBlue: "#E8F3FA",
  paleTeal: "#E7F5F5",
  paleGreen: "#EAF7EF",
  paleAmber: "#FFF3E0",
  paleRed: "#FDECEC",
  dark: "#12212B",
};

function text(slide, value, left, top, width, height, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left, top, width, height },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = value;
  shape.text.style = {
    typeface: "Aptos",
    fontSize: 16,
    color: C.ink,
    ...style,
  };
  return shape;
}

function card(slide, left, top, width, height, fill = C.white, line = C.line) {
  return slide.shapes.add({
    geometry: "roundRect",
    position: { left, top, width, height },
    fill,
    line: { style: "solid", fill: line, width: 1 },
    borderRadius: "rounded-lg",
    shadow: "shadow-sm",
  });
}

function header(slide, title, subtitle, page) {
  slide.background.fill = C.bg;
  text(slide, title, 58, 38, 900, 44, {
    typeface: "Aptos Display",
    fontSize: 31,
    bold: true,
    color: C.ink,
  });
  if (subtitle) {
    text(slide, subtitle, 60, 84, 980, 28, {
      fontSize: 13,
      color: C.muted,
    });
  }
  text(slide, "Source: Redfish dump from 172.24.169.72", 875, 672, 350, 20, {
    fontSize: 10,
    color: "#71808A",
    alignment: "right",
  });
  text(slide, String(page).padStart(2, "0"), 60, 672, 40, 20, {
    fontSize: 10,
    bold: true,
    color: C.blue,
  });
}

function chip(slide, value, left, top, width, fill, fg = C.white) {
  card(slide, left, top, width, 30, fill, fill);
  text(slide, value, left + 10, top + 7, width - 20, 16, {
    fontSize: 11,
    bold: true,
    color: fg,
    alignment: "center",
  });
}

function bullet(slide, items, left, top, width, accent = C.blue, size = 14, step = 42) {
  items.forEach((item, index) => {
    const y = top + index * step;
    slide.shapes.add({
      geometry: "ellipse",
      position: { left, top: y + 8, width: 7, height: 7 },
      fill: accent,
      line: { style: "solid", fill: accent, width: 0 },
    });
    text(slide, item, left + 18, y, width - 18, 32, {
      fontSize: size,
      color: C.muted,
    });
  });
}

function uriBlock(slide, label, uri, left, top, width, accent) {
  slide.shapes.add({
    geometry: "rect",
    position: { left, top: top + 5, width: 5, height: 31 },
    fill: accent,
    line: { style: "solid", fill: accent, width: 0 },
  });
  text(slide, label, left + 16, top, width - 16, 16, {
    fontSize: 11,
    bold: true,
    color: C.muted,
  });
  text(slide, uri, left + 16, top + 17, width - 16, 20, {
    fontSize: 12,
    color: C.ink,
  });
}

function sectionCard(
  slide,
  title,
  lines,
  left,
  top,
  width,
  height,
  accent,
  fill,
  bulletSize = 13,
  bulletStep = 42
) {
  card(slide, left, top, width, height, fill);
  slide.shapes.add({
    geometry: "rect",
    position: { left, top, width: 8, height },
    fill: accent,
    line: { style: "solid", fill: accent, width: 0 },
  });
  text(slide, title, left + 24, top + 22, width - 46, 26, {
    fontSize: 20,
    bold: true,
    color: C.ink,
  });
  bullet(slide, lines, left + 26, top + 70, width - 56, accent, bulletSize, bulletStep);
}

function inventoryTile(slide, title, lines, left, top, width, height, accent, fill) {
  card(slide, left, top, width, height, fill);
  slide.shapes.add({
    geometry: "rect",
    position: { left, top, width, height: 6 },
    fill: accent,
    line: { style: "solid", fill: accent, width: 0 },
  });
  text(slide, title, left + 16, top + 18, width - 32, 22, {
    fontSize: 16,
    bold: true,
    color: C.ink,
  });
  lines.forEach((line, index) => {
    text(slide, line, left + 16, top + 50 + index * 28, width - 32, 22, {
      fontSize: 11.5,
      color: index === 0 ? accent : C.muted,
      bold: index === 0,
    });
  });
}

// Slide 1
{
  const s = p.slides.add();
  s.background.fill = C.bg;
  chip(s, "SYSTEM MODEL REDFISH ANALYSIS", 60, 54, 250, C.blue);
  text(s, `${systemModel} Redfish Analysis`, 60, 112, 790, 96, {
    typeface: "Aptos Display",
    fontSize: 39,
    bold: true,
    color: C.ink,
  });
  text(
    s,
    "Management analysis for storage, BIOS, network, firmware/update, platform services, liquid cooling, and OEM controls.",
    62,
    218,
    810,
    48,
    { fontSize: 18, color: C.muted }
  );
  text(s, `Author: ${authorName}`, 62, 270, 480, 24, {
    fontSize: 14,
    bold: true,
    color: C.blue,
  });
  const facts = [
    ["System model", systemModel, C.teal, C.paleTeal],
    ["PID / chassis PN", chassisPid, C.blue, C.paleBlue],
    ["Chassis model", chassisModel, C.green, C.paleGreen],
  ];
  facts.forEach((fact, index) => {
    const x = 62 + index * 285;
    card(s, x, 302, 250, 96, fact[3], fact[2]);
    text(s, fact[0], x + 22, 324, 206, 18, {
      fontSize: 11,
      bold: true,
      color: fact[2],
    });
    text(s, fact[1], x + 22, 350, 206, 22, {
      fontSize: 16,
      bold: true,
      color: C.ink,
    });
  });
  const counts = [
    [String(fetched.length), "fetched resources"],
    [String(allUris.length), "unique URI paths"],
    [String(actionUris.length), "action targets"],
  ];
  counts.forEach((count, index) => {
    const x = 895;
    const y = 118 + index * 120;
    card(s, x, y, 250, 86, C.white);
    text(s, count[0], x + 24, y + 15, 92, 38, {
      typeface: "Aptos Display",
      fontSize: 32,
      bold: true,
      color: [C.blue, C.green, C.amber][index],
      alignment: "center",
    });
    text(s, count[1], x + 126, y + 27, 100, 24, {
      fontSize: 13,
      bold: true,
      color: C.ink,
    });
  });
  sectionCard(
    s,
    "Analysis focus",
    [
      "Inventory: chassis, fans, PSUs, adapters, disks, PCIe, CDU context",
      "Storage management, volumes, drives, erase/eject actions",
      "BIOS, boot, Secure Boot, and OEM fixed boot order",
      "Host, manager, SmartNIC, ConnectX, and NVLink networking",
      "Firmware inventory plus update-service validation",
      "Services settings plus power, fans, cooling, and leak detection",
    ],
    62,
    436,
    760,
    218,
    C.blue,
    C.white,
    11.5,
    24
  );
  header(s, "", "", 1);
  s.speakerNotes.textFrame.setText(
    `Title uses the observed system model ${observedSystemModel}. PID/chassis part number is ${chassisPid}. Counts come from /tmp/output4.txt.`
  );
}

// Slide 2
{
  const s = p.slides.add();
  header(
    s,
    "Inventory Coverage",
    "Baseline Redfish inventory surfaces before management workflows: chassis, fans, PSUs, adapters, disks, PCIe, and CDU context.",
    2
  );
  const top = 140;
  const left = 62;
  const w = 266;
  const gap = 20;
  inventoryTile(
    s,
    "Chassis",
    [
      "/redfish/v1/Chassis/1",
      "Model MBD-H14DSG-OM",
      "PID CSE-GP405LTS-R000NP",
      "Assembly + EnvironmentMetrics",
    ],
    left,
    top,
    w,
    176,
    C.blue,
    C.paleBlue
  );
  inventoryTile(
    s,
    "Fans",
    [
      "/ThermalSubsystem/Fans",
      "RearFanRPM: 3700 RPM",
      "PS1-4FanRPM: 5400 RPM",
      "ThermalSubsystem health OK",
    ],
    left + (w + gap),
    top,
    w,
    176,
    C.teal,
    C.paleTeal
  );
  inventoryTile(
    s,
    "PSUs",
    [
      "/PowerSubsystem/PowerSupplies",
      "4 AC PSUs, 6.6 kW each",
      "PWS-6K61G-2R",
      "Metrics + Assembly per bay",
    ],
    left + (w + gap) * 2,
    top,
    w,
    176,
    C.green,
    C.paleGreen
  );
  inventoryTile(
    s,
    "Network Adapters",
    [
      "/Chassis/1/NetworkAdapters",
      "Adapters 1..3",
      "SmartNIC_1 / SmartNIC_2",
      "HGX ConnectX 0..7",
    ],
    left + (w + gap) * 3,
    top,
    w,
    176,
    C.amber,
    C.paleAmber
  );
  inventoryTile(
    s,
    "Storage Disks",
    [
      "/redfish/v1/Systems/1/Storage",
      "HA-RAID: 2 SAS drives",
      "NVMeSSD: 8 NVMe drives",
      "Backplanes + drive bays",
    ],
    left,
    360,
    350,
    190,
    C.green,
    C.white
  );
  inventoryTile(
    s,
    "PCIe Devices",
    [
      "/Chassis/1/PCIeDevices",
      "NIC1, NIC2, NIC3",
      "/Chassis/1/PCIeSlots",
      "PCIeFunctions inventory",
    ],
    458,
    360,
    350,
    190,
    C.blue,
    C.white
  );
  inventoryTile(
    s,
    "CDU / Cooling Context",
    [
      "/ThermalSubsystem/LeakDetection",
      "CDU named in detector group",
      "No standalone CDU resource",
      "MEM Coldplate Warning",
    ],
    856,
    360,
    304,
    190,
    C.red,
    C.paleRed
  );
  card(s, 62, 585, 1098, 44, C.white);
  text(
    s,
    "Inventory note: PowerShelves are not exposed as explicit resources in this dump; power appears through chassis PSUs and HGX DCRegulator resources.",
    88,
    599,
    1045,
    20,
    { fontSize: 13, color: C.ink }
  );
  s.speakerNotes.textFrame.setText(
    "Inventory coverage slide intentionally comes before management sections. It lists the Redfish inventory surfaces for chassis, fans, PSUs, network adapters, storage disks, PCIe devices, and CDU/cooling context. CDU and PowerShelves are not standalone inventory resources in the captured dump."
  );
}

// Slide 3
{
  const s = p.slides.add();
  header(
    s,
    "Storage Management",
    "Redfish exposes HA-RAID, NVMeSSD, controllers, volumes, drives, backplanes, and state-changing actions.",
    3
  );
  sectionCard(
    s,
    "Inventory surface",
    [
      "/redfish/v1/Systems/1/Storage",
      "/redfish/v1/Systems/1/Storage/HA-RAID",
      "/redfish/v1/Systems/1/Storage/NVMeSSD",
      "/redfish/v1/Systems/1/Storage/HA-RAID/Controllers/1",
      "/redfish/v1/Systems/1/Storage/HA-RAID/Volumes",
    ],
    70,
    150,
    530,
    370,
    C.green,
    C.paleGreen
  );
  sectionCard(
    s,
    "Control surface",
    [
      "SmcStorage.CreateVolume",
      "SmcStorage.ClearVolumes",
      "SmcHARAIDController.Save",
      "SmcVolume.Delete / Indicate",
      "Drive.SecureErase",
      "OemDrive.Eject",
    ],
    650,
    150,
    500,
    370,
    C.amber,
    C.white
  );
  uriBlock(
    s,
    "NVMe example",
    "/redfish/v1/Chassis/NVMeSSD.0.Group.0.StorageBackplane/Drives/Disk.Bay.0",
    92,
    560,
    740,
    C.green
  );
  uriBlock(
    s,
    "HA-RAID action",
    "/redfish/v1/Systems/1/Storage/HA-RAID/Actions/Oem/SmcStorage.CreateVolume",
    92,
    610,
    740,
    C.amber
  );
  s.speakerNotes.textFrame.setText(
    "Storage management includes both read inventory and state-changing OEM actions. Exact storage URIs are in redfish-management-key-uris.tsv and the full referenced URI list."
  );
}

// Slide 4
{
  const s = p.slides.add();
  header(
    s,
    "BIOS Management",
    "BIOS management includes current attributes, boot policy, Secure Boot, fixed boot order, and reset/password actions.",
    4
  );
  card(s, 70, 150, 1080, 100, C.paleBlue, C.blue);
  text(s, "Observed BIOS version", 100, 178, 220, 20, {
    fontSize: 13,
    bold: true,
    color: C.blue,
  });
  text(s, "BIOS Date: 02/27/2026 Ver 1.3a", 330, 174, 470, 28, {
    fontSize: 22,
    bold: true,
    color: C.ink,
  });
  text(s, "System URI: /redfish/v1/Systems/1", 100, 214, 420, 18, {
    fontSize: 12,
    color: C.muted,
  });
  sectionCard(
    s,
    "Configuration URIs",
    [
      "/redfish/v1/Systems/1/Bios",
      "/redfish/v1/Systems/1/SecureBoot",
      "/redfish/v1/Systems/1/SecureBoot/SecureBootDatabases",
      "/redfish/v1/Systems/1/Oem/Supermicro/FixedBootOrder",
      "/redfish/v1/Systems/1/Boot/Certificates",
    ],
    70,
    290,
    530,
    300,
    C.blue,
    C.white
  );
  sectionCard(
    s,
    "Actions and settings",
    [
      "Bios.ResetBios",
      "Bios.ChangePassword",
      "SecureBoot.ResetKeys",
      "BootSourceOverrideTarget values present",
      "HTTP boot policy and HTTPS boot certificate fields present",
    ],
    650,
    290,
    500,
    300,
    C.teal,
    C.paleTeal
  );
  s.speakerNotes.textFrame.setText(
    "BIOS attributes in the dump include QuietBoot, boot retry, serial redirection, HTTP boot policy, KMS fields, SMBIOS event logging, Secure Boot state, and HTTPS boot certificate management fields."
  );
}

// Slide 5
{
  const s = p.slides.add();
  header(
    s,
    "Network Management",
    "Network management spans host Ethernet, chassis adapters, SmartNICs, manager Ethernet, ConnectX, and NVLink fabric.",
    5
  );
  sectionCard(
    s,
    "Host and chassis network",
    [
      "/redfish/v1/Systems/1/EthernetInterfaces",
      "/redfish/v1/Systems/1/NetworkInterfaces/1",
      "/redfish/v1/Chassis/1/NetworkAdapters",
      "/redfish/v1/Chassis/SmartNIC_1/NetworkAdapters/1",
      "/redfish/v1/Chassis/SmartNIC_2/NetworkAdapters/1",
    ],
    70,
    150,
    520,
    330,
    C.blue,
    C.white
  );
  sectionCard(
    s,
    "HGX and fabric network",
    [
      "/redfish/v1/Chassis/HGX_ConnectX_0/NetworkAdapters/ConnectX_NIC_0",
      "/redfish/v1/Fabrics/HGX_NVLinkFabric_0",
      "/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_0",
      "/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_0/Ports",
      "/redfish/v1/Fabrics/HGX_NVLinkFabric_0/Switches/NVSwitch_0/SwitchMetrics",
    ],
    640,
    150,
    520,
    330,
    C.amber,
    C.paleAmber
  );
  card(s, 70, 525, 1090, 70, C.paleTeal, C.teal);
  text(s, "Management interface", 100, 546, 170, 20, {
    fontSize: 13,
    bold: true,
    color: C.teal,
  });
  text(
    s,
    "/redfish/v1/Managers/HGX_BMC_0/EthernetInterfaces/usb0 exposes DHCP, DNS/NTP flags, host/FQDN, static address, and name-server fields.",
    270,
    540,
    830,
    30,
    { fontSize: 15, color: C.ink }
  );
  s.speakerNotes.textFrame.setText(
    "Network slide separates host/chassis interfaces from HGX/NVLink fabric and manager management network settings."
  );
}

// Slide 6
{
  const s = p.slides.add();
  header(
    s,
    "Firmware and Update Management",
    "Firmware inventory links are visible; the update execution mechanism requires a direct UpdateService validation query.",
    6
  );
  sectionCard(
    s,
    "Firmware inventory URIs",
    [
      "/redfish/v1/UpdateService/FirmwareInventory/BIOS",
      "/redfish/v1/UpdateService/FirmwareInventory/Golden_BIOS",
      "/redfish/v1/UpdateService/FirmwareInventory/Backup_BIOS",
      "/redfish/v1/UpdateService/FirmwareInventory/HGX_FW_BMC_0",
      "/redfish/v1/Managers/HGX_BMC_0 links ActiveSoftwareImage to HGX_FW_BMC_0",
    ],
    70,
    150,
    600,
    330,
    C.teal,
    C.paleTeal
  );
  sectionCard(
    s,
    "Validation checklist",
    [
      "Query /redfish/v1/UpdateService directly",
      "Confirm SimpleUpdate, multipart, or upload URI",
      "Check FirmwareInventory collection",
      "Check SoftwareInventory collection",
      "Capture Task/Job URI behavior",
      "Re-read inventory after update",
    ],
    720,
    150,
    430,
    330,
    C.red,
    C.paleRed
  );
  card(s, 70, 525, 1080, 70, C.white);
  text(s, "Observed firmware versions include BIOS, HA-RAID controller firmware, HGX BMC firmware, GPU firmware, NVSwitch firmware, NIC firmware, and drive firmware state.", 100, 546, 1000, 25, {
    fontSize: 15,
    color: C.ink,
  });
  s.speakerNotes.textFrame.setText(
    "Do not claim full update implementation from the dump alone. The dump contains firmware inventory references and in-band update policy fields for some HGX IRoT GPU components, but not the full UpdateService body."
  );
}

// Slide 7
{
  const s = p.slides.add();
  header(
    s,
    "Platform Services: SMTP, Syslog, NTP, DNS",
    "The dump exposes manager network services and DNS/NTP behavior. SMTP is not observed in the captured resource walk.",
    7
  );
  sectionCard(
    s,
    "ManagerNetworkProtocol",
    [
      "/redfish/v1/Managers/HGX_BMC_0/NetworkProtocol",
      "HTTP enabled on port 80",
      "HTTPS disabled in captured state",
      "SSH enabled on port 22",
      "FQDN and HostName: hgxb300",
    ],
    70,
    150,
    520,
    330,
    C.blue,
    C.paleBlue
  );
  sectionCard(
    s,
    "Syslog, DNS, NTP, SMTP",
    [
      "Syslog: Oem.Nvidia.Rsyslog exists, state Disabled",
      "Rsyslog transport: TCP, TLS Disabled, port 0",
      "DNS: DHCP UseDNSServers true; NameServers empty",
      "NTP: DHCP UseNTPServers true",
      "SMTP: not observed in this dump",
    ],
    640,
    150,
    520,
    330,
    C.amber,
    C.paleAmber
  );
  uriBlock(
    s,
    "Manager Ethernet settings",
    "/redfish/v1/Managers/HGX_BMC_0/EthernetInterfaces/usb0",
    90,
    540,
    620,
    C.green
  );
  uriBlock(
    s,
    "Manager network protocol settings",
    "/redfish/v1/Managers/HGX_BMC_0/NetworkProtocol",
    90,
    595,
    620,
    C.blue
  );
  s.speakerNotes.textFrame.setText(
    "This slide is intentionally explicit: SMTP is not observed in the captured output. If SMTP is required, query the ServiceRoot, Managers, EventService, and OEM manager settings directly."
  );
}

// Slide 8
{
  const s = p.slides.add();
  header(
    s,
    "Sessions, KVM, and Virtual Media Management",
    "KVM and virtual media controls are visible; SessionService itself is not present in the captured resource walk.",
    8
  );
  sectionCard(
    s,
    "Session and KVM surface",
    [
      "SessionService: not observed in dump",
      "/redfish/v1/Systems/1",
      "GraphicalConsole: KVMIP",
      "KVM port 5900; max 4 sessions",
      "SerialConsole: SSH/IPMI settings",
      "SOL command present for serial console",
    ],
    70,
    150,
    520,
    340,
    C.blue,
    C.paleBlue,
    13,
    38
  );
  sectionCard(
    s,
    "Virtual media URIs",
    [
      "/redfish/v1/Managers/1/VirtualMedia",
      "VirtualMedia1, VirtualMedia2, VirtualMedia3",
      "MediaTypes: CD, DVD, Floppy, USBStick",
      "ConnectedVia NotConnected; Inserted false",
      "VirtualMedia.InsertMedia",
      "VirtualMedia.EjectMedia",
    ],
    640,
    150,
    520,
    340,
    C.green,
    C.paleGreen,
    13,
    38
  );
  card(s, 70, 530, 1090, 82, C.white);
  uriBlock(
    s,
    "Insert media action",
    "/redfish/v1/Managers/1/VirtualMedia/VirtualMedia1/Actions/VirtualMedia.InsertMedia",
    94,
    552,
    500,
    C.green
  );
  uriBlock(
    s,
    "Eject media action",
    "/redfish/v1/Managers/1/VirtualMedia/VirtualMedia1/Actions/VirtualMedia.EjectMedia",
    635,
    552,
    500,
    C.blue
  );
  s.speakerNotes.textFrame.setText(
    "The capture does not include /redfish/v1/SessionService. KVM information is exposed through GraphicalConsole on /redfish/v1/Systems/1. VirtualMedia has three members under /redfish/v1/Managers/1/VirtualMedia, each with InsertMedia and EjectMedia actions."
  );
}

// Slide 9
{
  const s = p.slides.add();
  header(
    s,
    "Logs and Technical Support Collection",
    "LogServices links are broad; ManagerDiagnosticData is fetched and can seed a technical-support collection workflow.",
    9
  );
  sectionCard(
    s,
    "Log collection surfaces",
    [
      "/redfish/v1/Systems/1/LogServices",
      "/redfish/v1/Managers/HGX_BMC_0/LogServices",
      "/redfish/v1/Chassis/HGX_BMC_0/LogServices",
      "/redfish/v1/Chassis/HGX_Chassis_0/LogServices",
      "HGX GPU, NVSwitch, ConnectX LogServices links",
      "Follow-up: query collections and Entries",
    ],
    70,
    150,
    540,
    350,
    C.amber,
    C.paleAmber,
    12.5,
    38
  );
  sectionCard(
    s,
    "Technical support data",
    [
      "/redfish/v1/Managers/HGX_BMC_0/ManagerDiagnosticData",
      "MemoryStatistics present",
      "ProcessorStatistics present",
      "FreeStorageSpaceKiB: 15408",
      "ServiceRootUptimeSeconds: 606000",
      "Use with LogServices for support bundle",
    ],
    650,
    150,
    510,
    350,
    C.teal,
    C.paleTeal,
    13,
    38
  );
  card(s, 70, 545, 1090, 70, C.white);
  text(
    s,
    "Collection note: this dump links many LogServices resources but does not expand their Entries; collect LogServices/Entries plus ManagerDiagnosticData for support evidence.",
    100,
    566,
    1000,
    26,
    { fontSize: 14, color: C.ink }
  );
  s.speakerNotes.textFrame.setText(
    "Logs slide separates log service discovery from fetched diagnostic data. ManagerDiagnosticData is fetched; LogServices links are present across System, Manager, HGX chassis, GPUs, NVSwitch, ConnectX, and SMA resources, but entries were not expanded in this dump."
  );
}

// Slide 10
{
  const s = p.slides.add();
  header(
    s,
    "Power, Fans, and Cooling Management",
    "Power, fan, thermal, leak-detection, and CDU context appear as monitoring/control surfaces; PowerShelves are not named explicitly.",
    10
  );
  sectionCard(
    s,
    "Power and fan management",
    [
      "/redfish/v1/Chassis/1/PowerSubsystem",
      "4 AC PSUs; 26.4 kW chassis capacity",
      "PSU metrics and assembly per bay",
      "HGX DCRegulators: HSCC_0..4, HSC_0..1",
      "RearFanRPM 3700; PS1-4FanRPM 5400",
      "PowerShelves: no explicit resource observed",
    ],
    70,
    150,
    520,
    350,
    C.green,
    C.paleGreen,
    12.5,
    38
  );
  sectionCard(
    s,
    "Cooling and CDU monitoring",
    [
      "/redfish/v1/Chassis/1/ThermalSubsystem/ThermalMetrics",
      "/redfish/v1/Chassis/1/EnvironmentMetrics",
      "/redfish/v1/Chassis/1/ThermalSubsystem/LeakDetection",
      "CDU appears in detector group context",
      "MEM Coldplate: Warning",
      "LiquidLeak sensor: Reading 0, Health OK",
    ],
    640,
    150,
    520,
    350,
    C.red,
    C.paleRed,
    12.5,
    38
  );
  card(s, 70, 540, 1090, 80, C.white);
  uriBlock(
    s,
    "PSU metrics",
    "/PowerSubsystem/PowerSupplies/{id}/Metrics",
    95,
    562,
    330,
    C.green
  );
  uriBlock(
    s,
    "Fan collection",
    "/Chassis/1/ThermalSubsystem/Fans",
    455,
    562,
    300,
    C.blue
  );
  uriBlock(
    s,
    "CDU / leak context",
    "/Chassis/1/ThermalSubsystem/LeakDetection",
    785,
    562,
    330,
    C.red
  );
  s.speakerNotes.textFrame.setText(
    "Power, fans, and cooling management combines chassis PSUs, HGX DCRegulator resources, fan resources, thermal metrics, environment metrics, and leak detection. CDU appears only as the LeakDetection group name. PowerShelves were not observed as explicit Redfish resources."
  );
}

// Slide 11
{
  const s = p.slides.add();
  header(
    s,
    "OEM Controls and Exact URI Deliverables",
    "Use the deck for analysis and the TSV files as the exact URI source of truth.",
    11
  );
  sectionCard(
    s,
    "OEM / action categories",
    [
      "System reset and decommission",
      "BIOS reset and password change",
      "Secure Boot reset keys",
      "Storage create/delete/clear/save",
      "Drive secure erase and eject",
      "NetworkAdapter.Reset and Switch.Reset",
      "NVIDIA GPU/HGX manager and error controls",
    ],
    70,
    150,
    520,
    400,
    C.red,
    C.paleRed
  );
  sectionCard(
    s,
    "Generated URI files",
    [
      "redfish-all-referenced-uris.tsv",
      "redfish-all-fetched-uris.tsv",
      "redfish-all-action-uris.tsv",
      "redfish-uri-area-counts.tsv",
      "redfish-management-key-uris.tsv",
      "redfish-metrics-uris.tsv",
      "redfish-inband-bios-registry-uris.tsv",
    ],
    640,
    150,
    520,
    400,
    C.green,
    C.paleGreen
  );
  card(s, 70, 585, 1090, 50, C.white);
  text(
    s,
    "Governance note: treat action URIs as controlled operations. Validate payload schema, RBAC, audit logging, and rollback behavior before automating.",
    100,
    601,
    1000,
    20,
    { fontSize: 14, color: C.ink }
  );
  s.speakerNotes.textFrame.setText(
    "The exact URI files are generated in the workspace outputs directory. The full referenced URI file contains every unique /redfish/v1 URI found anywhere in /tmp/output4.txt."
  );
}

// Slide 12
{
  const s = p.slides.add();
  header(
    s,
    "In-band NIC and BIOS Registry Handling",
    "Host-to-manager in-band networking and BIOS registry references are visible; some linked resources need follow-up fetches.",
    12
  );
  sectionCard(
    s,
    "In-band host-to-manager NIC",
    [
      "/redfish/v1/Systems/1/EthernetInterfaces/ToManager",
      "Host Ethernet Interface; LinkUp; InterfaceEnabled true",
      "Static 169.254.3.1/24; gateway 169.254.3.254",
      "Speed 100 Mbps; MTU 1500; AutoNeg true",
      "Oem.Supermicro USBConnection: RNDIS",
      "Links to /redfish/v1/Managers/1/HostInterfaces/1",
    ],
    70,
    150,
    520,
    330,
    C.teal,
    C.paleTeal,
    12.2,
    38
  );
  sectionCard(
    s,
    "Other NIC surfaces",
    [
      "/redfish/v1/Systems/1/EthernetInterfaces: 7 members",
      "AOC LAN 1..4: SmartNIC-linked, LinkDown in capture",
      "AOC LAN 5..6: AOM-GP805-IO, LinkUp at 1 Gbps",
      "/redfish/v1/Systems/1/NetworkInterfaces/1",
      "SmartNIC_1 and SmartNIC_2 adapters, ports, functions",
      "System IPMIHostInterface.ServiceEnabled: true",
    ],
    640,
    150,
    520,
    330,
    C.blue,
    C.white,
    12.2,
    38
  );
  sectionCard(
    s,
    "BIOS Registry handling",
    [
      "/redfish/v1/Systems/1/Bios exposes AttributeRegistry BiosAttributeRegistry.v1_0_0",
      "SettingsObject /redfish/v1/Systems/1/Bios/SD is referenced, not fetched",
      "ChangePasswordActionInfo is referenced, not fetched",
      "No /redfish/v1/Registries BIOS registry document was captured",
    ],
    70,
    505,
    1090,
    145,
    C.amber,
    C.paleAmber,
    10.9,
    21
  );
  s.speakerNotes.textFrame.setText(
    "In-band NIC handling: ToManager is a fetched EthernetInterface that links to a Manager HostInterface resource, but /redfish/v1/Managers/1/HostInterfaces/1 itself was not fetched. BIOS registry handling: /Systems/1/Bios references BiosAttributeRegistry.v1_0_0, while the registry document, BIOS SD settings object, and ChangePassword ActionInfo require follow-up queries."
  );
}

// Slide 13
{
  const s = p.slides.add();
  header(
    s,
    "Metrics Coverage and Collection URIs",
    "Metrics are broad across system, chassis, HGX GPU, ConnectX, and NVLink surfaces; exact fetched URIs are exported separately.",
    13
  );
  const kpis = [
    [String(metricsFetched.length), "fetched metrics resources", C.blue],
    [
      String(metricCountByGroup.get("HGX GPU processor/port metrics") || 0),
      "HGX GPU metric URIs",
      C.green,
    ],
    [
      String(metricCountByGroup.get("NVLink fabric switch port metrics") || 0),
      "NVLink fabric metric URIs",
      C.amber,
    ],
  ];
  kpis.forEach((item, index) => {
    const x = 70 + index * 370;
    card(s, x, 135, 330, 92, C.white);
    text(s, item[0], x + 24, 152, 105, 42, {
      typeface: "Aptos Display",
      fontSize: 34,
      bold: true,
      color: item[2],
      alignment: "center",
    });
    text(s, item[1], x + 146, 164, 150, 34, {
      fontSize: 13,
      bold: true,
      color: C.ink,
    });
  });
  sectionCard(
    s,
    "System and chassis metrics",
    [
      `CPU processor/environment metrics: ${metricCountByGroup.get("CPU processor/environment metrics") || 0}`,
      `DIMM memory/environment metrics: ${metricCountByGroup.get("DIMM memory/environment metrics") || 0}`,
      `Chassis PSU metrics: ${metricCountByGroup.get("Chassis PSU metrics") || 0}`,
      `Chassis thermal/environment metrics: ${
        (metricCountByGroup.get("Chassis thermal metrics") || 0) +
        (metricCountByGroup.get("Chassis environment metrics") || 0)
      }`,
      "/redfish/v1/Chassis/1/ThermalSubsystem/ThermalMetrics",
      "/redfish/v1/Chassis/1/EnvironmentMetrics",
    ],
    70,
    265,
    520,
    285,
    C.teal,
    C.paleTeal,
    12.2,
    35
  );
  sectionCard(
    s,
    "HGX, ConnectX, and fabric metrics",
    [
      `HGX GPU processor/port metrics: ${metricCountByGroup.get("HGX GPU processor/port metrics") || 0}`,
      `NVLink fabric switch port metrics: ${metricCountByGroup.get("NVLink fabric switch port metrics") || 0}`,
      `HGX chassis/component metrics: ${metricCountByGroup.get("HGX chassis/component environment/thermal metrics") || 0}`,
      `HGX ConnectX port metrics: ${metricCountByGroup.get("HGX ConnectX port metrics") || 0}`,
      "/redfish/v1/Fabrics/HGX_NVLinkFabric_0/...",
      "/redfish/v1/Chassis/HGX_ConnectX_*/.../Metrics",
    ],
    640,
    265,
    520,
    285,
    C.green,
    C.paleGreen,
    12.2,
    35
  );
  card(s, 70, 585, 1090, 50, C.white);
  uriBlock(
    s,
    "Metrics TSV",
    "outputs/redfish-metrics-uris.tsv contains every fetched metrics URI with group and source line",
    95,
    592,
    1010,
    C.blue
  );
  s.speakerNotes.textFrame.setText(
    `Metrics coverage is generated from fetched resources whose URI contains Metrics. The deck exports ${metricsPath} with ${metricsFetched.length} fetched metrics URIs and their group classifications.`
  );
}

for (const [index, slide] of p.slides.items.entries()) {
  const stem = `slide-${String(index + 1).padStart(2, "0")}`;
  const png = await p.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(
    path.join(previewDir, `${stem}.png`),
    new Uint8Array(await png.arrayBuffer())
  );
  const layout = await slide.export({ format: "layout" });
  await fs.writeFile(path.join(layoutDir, `${stem}.layout.json`), await layout.text());
}

const montage = await p.export({ format: "webp", montage: true, scale: 1 });
await fs.writeFile(
  path.join(previewDir, "deck-montage.webp"),
  new Uint8Array(await montage.arrayBuffer())
);

const exported = await PresentationFile.exportPptx(p);
await exported.save(pptxPath);

await fs.writeFile(
  path.join(qaDir, "visual-qa.txt"),
  [
    "Visual QA",
    `Deck: ${pptxPath}`,
    `Slide count: ${p.slides.items.length}`,
    `Rendered previews: ${previewDir}`,
    `Layout JSON: ${layoutDir}`,
    "",
    "Checks performed:",
    "- Rendered every slide to PNG.",
    "- Rendered deck montage.",
    "- Used editable shapes and text.",
    "- Exact URI inventory is in TSV files rather than compressed into slide body text.",
    "- Speaker notes include source caveats.",
    "",
    "Caveats:",
    "- SMTP is not observed in the captured dump.",
    "- UpdateService root body is not present in the dump; update mechanism validation remains required.",
    "- BIOS AttributeRegistry is referenced, but the registry document itself was not fetched.",
    "- /redfish/v1/Managers/1/HostInterfaces/1 is referenced from ToManager, but not fetched as a standalone resource.",
  ].join("\n")
);

console.log(
  JSON.stringify(
    {
      pptxPath,
      allReferencedPath,
      allFetchedPath,
      actionsPath,
      areaCountsPath,
      managementKeyPath,
      metricsPath,
      inbandBiosPath,
      sourceNotes: path.join(tmpDir, "source-notes.txt"),
      slidePlan: path.join(tmpDir, "slide-plan.txt"),
      qaPath: path.join(qaDir, "visual-qa.txt"),
      previewDir,
      layoutDir,
      counts: {
        fetched: fetched.length,
        referenced: allUris.length,
        actions: actionUris.length,
        metrics: metricsFetched.length,
      },
      observed: {
        smtp: contains("SMTP") || contains("Smtp"),
        syslog: contains("Rsyslog"),
        dns: contains("UseDNSServers"),
        ntp: contains("UseNTPServers"),
      },
    },
    null,
    2
  )
);
