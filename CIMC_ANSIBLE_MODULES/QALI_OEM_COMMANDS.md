# QALI OEM Redfish Commands And Resources

This document summarizes the Cisco CIMC OEM Redfish commands and OEM resource paths that are visibly used in the QALI repositories under `/Users/rkrishn2/workspaces/qali`.

The goal is to separate:

- OEM actions QALI actively invokes
- OEM actions or paths QALI only validates or expects to exist
- OEM resources that should likely become first-class Ansible modules instead of staying hidden behind `cimc_rest_api`

## Scope

This pass focused on:

- `qali-test/teams/cimc`
- `qali-test/teams/cimc3`
- `qa_tests`
- `qali-infra`
- `intersight/qali-test`

The search emphasized:

- `/redfish/v1/.../Actions/Oem/...`
- `/redfish/v1/.../Oem/...`
- Cisco OEM registries
- repeated OEM payload patterns used in curl-based and library-based tests

## Executive Summary

QALI’s Cisco CIMC OEM usage clusters into these groups:

1. Firmware and host-side update orchestration
2. SUDI and signing flows
3. Support bundle export
4. KVM reset
5. Syslog OEM extensions
6. OEM opaque translation resources
7. OEM internal storage and FlexMMC resources
8. OEM registries and schema-validation targets
9. OEM action presence checks that are not clearly invoked in the repo snapshot

The most actively exercised OEM actions are:

- `CiscoUCSExtensions.UCSUpdate`
- `CiscoUCSExtensions.HostOSBootManagement`
- `CiscoUCSExtensions.SigningRequest`
- `CiscoUCSExtensions.ExportTechSupport`
- `CiscoUCSExtensions.ResetKVM`

## How QALI Accesses Redfish

QALI does not rely on one single client pattern.

Observed approaches:

- direct `curl` calls in stress and functional scripts
- `runtime_params.bmc_rf_root...` object access
- `server.qali_handle.redfish.root...` object access
- custom helper stacks such as `teams.cimc.library.redfishUtils`
- `from qali import redfish` wrappers in some test areas

Important note:

- I did not find evidence in this pass that QALI directly imports the external PyPI package as `import redfish`.
- I did find internal wrappers such as `from qali import redfish` and custom `redfishUtils`.

Evidence:

- [update_bmc_onnextboot.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/hsu_imm/update_bmc_onnextboot.py)
- [BMC-RF-HSU-086.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/hsu_imm/BMC-RF-HSU-086.py)
- [redfishUtils.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/library/redfishUtils.py)
- [test_pass.py](/Users/rkrishn2/workspaces/qali/qali-test/sandbox/snagaman/REDFISH/test_pass.py)

## Actively Invoked OEM Actions

| OEM action | URI | Method | Observed payload | Main use in QALI | Evidence |
|---|---|---|---|---|---|
| `CiscoUCSExtensions.UCSUpdate` | `/redfish/v1/UpdateService/Actions/Oem/CiscoUCSExtensions.UCSUpdate` | `POST` | `ApplyTime`, `ForceUpdate`, `ImageRepository`, `TransferProtocol`, `Targets` | HSU and component firmware update workflows | [hsu-bios_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-bios_update_stress.sh), [hsu-cimc_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-cimc_update_stress.sh), [hsu-gpu_individual_T4_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-gpu_individual_T4_update_stress.sh) |
| `CiscoUCSExtensions.HostOSBootManagement` | `/redfish/v1/Managers/CIMC/Actions/Oem/CiscoUCSExtensions.HostOSBootManagement` | `POST` | `BootOption`, `ImageRepository`, `TransferProtocol`, `Mode` | Discovery or host boot prep before update flows | [hsu_discovery_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu_discovery_stress.sh), [hsu-dcpmm_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-dcpmm_update_stress.sh) |
| `CiscoUCSExtensions.SigningRequest` | `/redfish/v1/Managers/CIMC/Actions/Oem/CiscoUCSExtensions.SigningRequest` | `POST` | `HashToSign`, `RequestID`, `RequestedSignatureAlgorithm` | SUDI and signing validation | [BMC-Redfish-SUDI-TAM-014.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/redfishSudi/BMC-Redfish-SUDI-TAM-014.py), [BMC-Redfish-SUDI-TAM-015.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/redfishSudi/BMC-Redfish-SUDI-TAM-015.py), [BMC-Redfish-SUDI-TAM-016.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/redfishSudi/BMC-Redfish-SUDI-TAM-016.py) |
| `CiscoUCSExtensions.ExportTechSupport` | `/redfish/v1/Managers/CIMC/Actions/Oem/CiscoUCSExtensions.ExportTechSupport` | `POST` | `Protocol`, `RemotePath`, `RemoteFilename`, `RemoteHostname` | Tech-support archive generation and upload | [tech_support-stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/tech_support-stress.sh) |
| `CiscoUCSExtensions.ResetKVM` | `/redfish/v1/Managers/CIMC/NetworkProtocol/Actions/Oem/CiscoUCSExtensions.ResetKVM` | `POST` | none shown in the scripts | Reset virtual KVM service/session path | [redfish_kvm_reset_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/redfish_kvm_reset_stress.sh) |

## Detailed Notes For Each Invoked OEM Action

### `CiscoUCSExtensions.UCSUpdate`

This is by far the most heavily used OEM action in QALI.

Observed common payload shape:

```json
{
  "ApplyTime": "Immediate|OnNextBoot",
  "ForceUpdate": true,
  "ImageRepository": "https://<repo>/<path>",
  "TransferProtocol": "VMEDIA-HTTPS",
  "Targets": ["/redfish/v1/UpdateService/FirmwareInventory/<component>"]
}
```

Observed target examples:

- `BIOS`
- `CIMC`
- `Board_Controller`
- `DIMM-slot-DIMM_P1_A2`
- `UCS-M2-HWRAID-slot-MSTOR-RAID`
- `UCSX-X10C-RAIDF-slot-MRAID`
- `UCSX-V4-Q25GME_<serial>`
- `UCSX-V4-Q25GML_<serial>`
- `UCSX-V4-D100GML_<serial>`
- `UCSX-ML-V5D200G_<serial>`
- `HDD-model-<model>-serial-<serial>`
- GPU inventory targets such as `UCSC-GPU-A40-...`, `UCSC-GPU-A100-...`, `UCSC-GPU-A16-...`, `UCSC-GPU-T4-...`

QALI coverage is strongly firmware-component oriented, which means the future Ansible layer should support:

- arbitrary firmware targets
- both `Immediate` and `OnNextBoot`
- repository URL input
- multi-target or single-target payload assembly

Representative evidence:

- [hsu-bios_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-bios_update_stress.sh)
- [hsu-cimc_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-cimc_update_stress.sh)
- [hsu-board_ctrl_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-board_ctrl_update_stress.sh)
- [hsu-HDD_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-HDD_update_stress.sh)
- [hsu-vic_D100GML_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-vic_D100GML_update_stress.sh)

### `CiscoUCSExtensions.HostOSBootManagement`

Observed payload shape:

```json
{
  "BootOption": "Immediate",
  "ImageRepository": "<repo-path>",
  "TransferProtocol": "VMEDIA-HTTPS",
  "Mode": "Discovery"
}
```

QALI appears to use this as a host OS discovery or boot-prep step ahead of some update flows, especially GPU and DCPMM scenarios.

Representative evidence:

- [hsu_discovery_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu_discovery_stress.sh)
- [hsu-gpu_individual_A100_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-gpu_individual_A100_update_stress.sh)
- [hsu-dcpmm_update_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/hsu-dcpmm_update_stress.sh)

### `CiscoUCSExtensions.SigningRequest`

Observed payload shape:

```json
{
  "HashToSign": "<base64>",
  "RequestID": "<string>",
  "RequestedSignatureAlgorithm": "ECCsecp256r1"
}
```

QALI posts the request, then re-reads manager data and validates returned signing and certificate information.

Representative evidence:

- [BMC-Redfish-SUDI-TAM-014.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/redfishSudi/BMC-Redfish-SUDI-TAM-014.py)

### `CiscoUCSExtensions.ExportTechSupport`

Observed payload shape:

```json
{
  "Protocol": "TFTP",
  "RemotePath": "",
  "RemoteFilename": "<file>.tgz",
  "RemoteHostname": "<remote host>"
}
```

This is clearly a first-class OEM action and should likely map to a dedicated module instead of being folded into a generic REST fallback.

Representative evidence:

- [tech_support-stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/tech_support-stress.sh)

### `CiscoUCSExtensions.ResetKVM`

This appears as a no-payload KVM reset action under `NetworkProtocol`.

Representative evidence:

- [redfish_kvm_reset_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/redfish_kvm_reset_stress.sh)

## OEM Actions That Are Validated Or Expected, Not Clearly Invoked

These are important because QALI knows about them, but the current repo snapshot does not show the same degree of active command execution as the actions above.

### `#CiscoUCSExtensions.TestRemoteSyslogCfg`

Path:

- `/redfish/v1/Managers/CIMC/LogServices/CIMC/Actions/Oem/CiscoUCSExtensions.TestRemoteSyslogCfg`

What QALI does:

- validates that the action is advertised in the `Actions.Oem` block of the CIMC log service
- compares `Oem.Cisco.SyslogConnectionInfo` and `MinimumSeverityLevel` against Intersight policy expectations

Evidence:

- [server_syslog.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/switch/intersight/lib/checker/starship/server_syslog.py)

### `#CiscoUCSExtensions.ResetBIOSCMOS`

Path:

- `/redfish/v1/Systems/ID/Actions/Oem/ComputerSystem.ResetBIOSCMOS`

What QALI does:

- appears in `all_redfish_auto_data.xml` as an expected OEM action exposed by the system resource
- this looks like schema or action-advertisement validation rather than an actively executed command in the files I inspected

Evidence:

- [all_redfish_auto_data.xml](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/all_redfish_auto_data.xml)

## OEM Resources Used By QALI

### `Oem.Cisco` under `Managers/CIMC/LogServices/CIMC`

QALI explicitly validates these OEM fields:

- `SyslogConnectionInfo`
- `MinimumSeverityLevel`

These are used as part of syslog consistency validation, not just generic resource inspection.

Evidence:

- [server_syslog.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/switch/intersight/lib/checker/starship/server_syslog.py)

### `CiscoInternalStorage` and FlexMMC

Observed OEM paths:

- `/redfish/v1/Managers/CIMC/Oem/CiscoInternalStorage/FlexMMC`
- `/redfish/v1/Managers/CIMC/Oem/CiscoInternalStorage/FlexMMC/CiscoPartition/IMCImages`
- `/redfish/v1/Managers/CIMC/Oem/CiscoInternalStorage/FlexMMC/CiscoPartition/UserFiles`
- `/redfish/v1/Managers/CIMC/Oem/CiscoInternalStorage/FlexMMC/CiscoPartition/IMCImages/CiscoFile`
- `/redfish/v1/Managers/CIMC/Oem/CiscoInternalStorage/FlexMMC/CiscoPartition/UserFiles/CiscoFile`

What this tells us:

- QALI has explicit awareness of FlexMMC partitions and file endpoints
- these are not just opaque links; they are stable enough that the tests hardcode the resource paths

Evidence:

- [parameters.py](/Users/rkrishn2/workspaces/qali/qa_tests/user_stories/hci_tests/api/common/delete_vd_phoenix/parameters.py)

### `CiscoOpaque`

Observed path:

- `/redfish/v1/Oem/CiscoOpaque`

What QALI does:

- compares Redfish opaque output against backend/Jolt data
- inspects `OpaqueItems`
- uses the `URL` and `Hash` fields to map token files and derived opaque outputs

Evidence:

- [compareJoltvsRedfish.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/rf_opaque/compareJoltvsRedfish.py)
- [opaque_biosTokens.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc3/scripts/opaque/opaque_biosTokens.py)
- [opaque_bootOrder.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc3/scripts/opaque/opaque_bootOrder.py)
- [opaque_oneTimeBootPolicy.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc3/scripts/opaque/opaque_oneTimeBootPolicy.py)

### OEM Registries

Observed registry paths:

- `/redfish/v1/Registries/Oem/Cisco/Base.1.4.0.json`
- `/redfish/v1/Registries/Oem/Cisco/CiscoUCS.1.0.0.json`
- `/redfish/v1/Registries/Oem/Cisco/CiscoUcsSensorFaults.1.1.0.json`
- `/redfish/v1/Registries/Oem/Cisco/CiscoUcsHsu.1.0.0.json`
- `/redfish/v1/Registries/Oem/Cisco/CiscoUCSStorage.1.0.0.json`
- `/redfish/v1/Registries/Oem/Cisco/CiscoUcsOverallHealthStatus.1.0.0.json`

What QALI does:

- explicitly GETs these registries in stress coverage
- uses some of them implicitly for schema and message validation work

Evidence:

- [bmc_oem_registries_stress.sh](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc/scripts/standalone/bmc_oem_registries_stress.sh)

## What QALI Is Really Stressing

The repo snapshot suggests QALI’s Cisco CIMC OEM emphasis is strongest in these areas:

- HSU and component firmware updates
- host boot/discovery preparation for updates
- certificate or signing flows
- support bundle export
- KVM service control
- syslog OEM semantics
- opaque mapping resources
- internal storage and FlexMMC resources
- OEM registry availability

It is much less obvious in this snapshot that QALI is actively using large numbers of OEM storage mutation actions beyond firmware/update and FlexMMC-oriented resources.

## Implications For Our Ansible Collection

These QALI findings map naturally to dedicated modules instead of generic REST usage:

- `cimc_firmware`
  - should directly support `CiscoUCSExtensions.UCSUpdate`
- `cimc_install_prep_action`
  - should support `CiscoUCSExtensions.HostOSBootManagement`
- `cimc_signing_request_action`
  - new likely module for SUDI/signing request flows
- `cimc_tech_support_action`
  - new likely module for `ExportTechSupport`
- `cimc_kvm_action`
  - new likely module for `ResetKVM`
- `cimc_syslog_policy` or `cimc_syslog_action`
  - should account for `TestRemoteSyslogCfg` and OEM syslog connection info
- `cimc_internal_storage_policy`
  - should expand toward actual FlexMMC partition/file operations
- `cimc_opaque_info`
  - new likely module for `/redfish/v1/Oem/CiscoOpaque`
- `cimc_registry_info`
  - new likely module for OEM registry retrieval and validation support

## Gaps Between QALI And The Current Collection

The current collection already covers:

- firmware workflows
- install prep
- syslog policy
- internal storage base coverage

Still missing if we want to align with QALI’s OEM usage:

- first-class signing request module
- first-class tech-support export module
- first-class KVM reset/action module
- first-class opaque info module
- first-class OEM registry info module
- richer FlexMMC file and partition operations
- optional syslog test action support

## OEM Module Backlog

This section translates the QALI OEM findings into concrete module decisions for this collection.

### Already Covered By Existing Modules

These OEM-backed operations already have a reasonable module home in the current collection.

| OEM operation | Current module | Status | Notes |
|---|---|---|---|
| `CiscoUCSExtensions.UCSUpdate` | [cimc_firmware.py](/Users/rkrishn2/Documents/New%20project%207/plugins/modules/cimc_firmware.py) | Present | This is already the correct long-term module home for HSU and component firmware update flows. |
| `CiscoUCSExtensions.HostOSBootManagement` | [cimc_install_prep_action.py](/Users/rkrishn2/Documents/New%20project%207/plugins/modules/cimc_install_prep_action.py) | Present | This is the right module family for discovery and host boot/install preparation. |
| `CiscoInternalStorage/FlexMMC` base resource coverage | [cimc_internal_storage_policy.py](/Users/rkrishn2/Documents/New%20project%207/plugins/modules/cimc_internal_storage_policy.py), [cimc_internal_storage_policy_info.py](/Users/rkrishn2/Documents/New%20project%207/plugins/modules/cimc_internal_storage_policy_info.py) | Partial | Basic internal storage coverage exists, but FlexMMC file and partition operations are still incomplete. |

### Should Definitely Become First-Class Modules

These are stable operator-facing OEM workflows or OEM resource domains and should not remain hidden behind generic REST access.

| OEM operation or resource | Recommended module | Why it deserves a module | Current state |
|---|---|---|---|
| `CiscoUCSExtensions.ExportTechSupport` | `cimc_tech_support_action` | This is a clean operator workflow with a stable payload and clear outcome. | Missing |
| `CiscoUCSExtensions.SigningRequest` | `cimc_signing_request_action` | QALI uses it as a real signing and SUDI validation workflow, not just a debug hook. | Missing |
| `CiscoUCSExtensions.ResetKVM` | `cimc_kvm_action` | This is a concrete user operation and should not require raw URI knowledge. | Missing |
| `/redfish/v1/Oem/CiscoOpaque` | `cimc_opaque_info` | QALI actively inspects and compares opaque items, URLs, and hashes. | Missing |
| `/redfish/v1/Registries/Oem/Cisco/*` | `cimc_registry_info` | OEM registries are stable discovery and validation assets that belong in an info module. | Missing |

### Should Be Extended Inside Existing Modules

These are important OEM capabilities, but they fit better as options or sub-actions inside modules we already have rather than as standalone top-level modules.

| OEM operation | Best module home | Why |
|---|---|---|
| `#CiscoUCSExtensions.TestRemoteSyslogCfg` | [cimc_syslog_policy.py](/Users/rkrishn2/Documents/New%20project%207/plugins/modules/cimc_syslog_policy.py) | It is tightly tied to syslog configuration and validation rather than being a broad platform action. |
| `#CiscoUCSExtensions.ResetBIOSCMOS` | [cimc_bios_policy.py](/Users/rkrishn2/Documents/New%20project%207/plugins/modules/cimc_bios_policy.py) | It is best treated as a BIOS action or reset mode, not a separate module family. |
| FlexMMC file and partition management | [cimc_internal_storage_policy.py](/Users/rkrishn2/Documents/New%20project%207/plugins/modules/cimc_internal_storage_policy.py) | QALI hardcodes these endpoints, so the current module should grow to cover file and partition workflows directly. |

### Recommended Priority Order

If we want to align the collection with the OEM flows QALI actually uses, the next build order should be:

1. `cimc_tech_support_action`
2. `cimc_signing_request_action`
3. `cimc_kvm_action`
4. `cimc_opaque_info`
5. `cimc_registry_info`
6. expand `cimc_internal_storage_policy` for FlexMMC file and partition operations
7. expand `cimc_syslog_policy` with an optional syslog connectivity test action
8. expand `cimc_bios_policy` with BIOS CMOS reset support

### Practical Decision Rule

Based on the QALI evidence, an OEM feature should be a first-class Ansible module when at least one of these is true:

- QALI actively invokes it with a stable payload and clear operator intent
- the operation is a common lifecycle action an operator would reasonably automate directly
- the feature is important enough that callers should not need to know the raw Redfish OEM URI

An OEM feature should stay as an option inside an existing module when:

- it is tightly coupled to an existing policy domain such as BIOS or syslog
- it is more of a sub-action than a standalone lifecycle workflow

## Bottom Line

The OEM command surface QALI actually uses is smaller and more focused than “all OEM paths.”

The important OEM commands are:

- `UCSUpdate`
- `HostOSBootManagement`
- `SigningRequest`
- `ExportTechSupport`
- `ResetKVM`

The important OEM resources are:

- `Oem.Cisco` syslog fields
- `CiscoInternalStorage/FlexMMC`
- `CiscoOpaque`
- Cisco OEM registries

Those are the highest-value OEM features to turn into polished Ansible modules next.
