# CIMC_ANSIBLE_MODULES

Use this skill when designing, scoping, or implementing Ansible modules for Cisco CIMC Redfish management.

## Goal

Build a Cisco CIMC Ansible collection that:

- matches the functional breadth of Dell OpenManage iDRAC modules
- follows the naming and UX style of Cisco Intersight modules
- uses DMTF Redfish where possible
- uses Cisco OEM Redfish resources and actions where needed
- remains testable against both schema and behavior

## Design Rules

1. Prefer resource-oriented modules over giant generic command wrappers.
2. Use `*_info` modules for retrieval/discovery.
3. Keep one raw fallback module such as `cimc_rest_api`.
4. Model async operations explicitly with task/job polling support.
5. Preserve Intersight-style ergonomics:
   - focused module names
   - common auth/connection args
   - `state: present/absent` for config resources
   - readable parameters instead of opaque payload blobs
6. Treat OEM features as first-class where CIMC extends beyond standard Redfish.

## Primary References

- Capability matrix: [cimc_ansible_module_matrix.md](/Users/rkrishn2/Documents/New%20project%207/CIMC_ANSIBLE_MODULES/cimc_ansible_module_matrix.md)
- Cisco CIMC Redfish implementation:
  - [config.c](/Users/rkrishn2/workspaces/sums-develop/apps/cisco/credfish/src/src/platforms/CSeriesM5/config.c)
  - [oem_features.h](/Users/rkrishn2/workspaces/sums-develop/apps/cisco/credfish/src/src/platforms/cseries/oem_features.h)
  - [ComputerSystem.v1_15_0.c](/Users/rkrishn2/workspaces/sums-develop/apps/cisco/credfish/src/src/providers/bmc/cseries/ComputerSystem.v1_15_0.c)
  - [Certificate.v1_3_0.c](/Users/rkrishn2/workspaces/sums-develop/apps/cisco/credfish/src/src/providers/bmc/cseries/Certificate.v1_3_0.c)
  - [CiscoInternalStorage.v1_0_0.c](/Users/rkrishn2/workspaces/sums-develop/apps/cisco/credfish/src/src/providers/oem/CiscoInternalStorage.v1_0_0.c)
- Intersight module style:
  - [intersight_bios_policy.py](/Users/rkrishn2/.ansible/collections/ansible_collections/cisco/intersight/plugins/modules/intersight_bios_policy.py)
  - [intersight_virtual_media_policy.py](/Users/rkrishn2/.ansible/collections/ansible_collections/cisco/intersight/plugins/modules/intersight_virtual_media_policy.py)
  - [intersight_rest_api.py](/Users/rkrishn2/.ansible/collections/ansible_collections/cisco/intersight/plugins/modules/intersight_rest_api.py)
- Test patterns:
  - [overview.rst](/Users/rkrishn2/workspaces/qali/qali-infra/docs/overview/overview.rst)
  - [schema_validate_bmc.py](/Users/rkrishn2/workspaces/qali/qali-test/teams/cimc3/deprecated/scripts/DMTF_schema_validator/schema_validate_bmc.py)
  - [apiactions_utils.py](/Users/rkrishn2/workspaces/qali/qa_tests/user_stories/emulator_test/standalone/mustang/api/server_actions/apiactions_utils.py)

## Recommended Workflow

1. Start from the capability matrix and choose one functional area.
2. Confirm whether the resource should be:
   - policy/config module
   - action/workflow module
   - info/inventory module
3. Map standard Redfish URIs first, then layer Cisco OEM support.
4. Define idempotent parameters before thinking about request payloads.
5. Add async/task behavior for firmware, reset, diagnostics, and install flows.
6. Add tests in three layers:
   - argument and idempotency tests
   - schema/resource contract tests
   - end-to-end behavioral tests

## Collection Shape

The intended collection shape is large and explicit. Around 60-80 modules is acceptable if it keeps each module coherent and Intersight-like.
