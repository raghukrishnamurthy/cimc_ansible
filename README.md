# CIMC Ansible Modules

This repository contains Cisco CIMC Redfish and OEM-focused Ansible modules, examples, documentation, and tests.

Unified Edge and Intersight fleet automation lives separately in `raghukrishnamurthy/unified_edge`.

## Scope

- CIMC Redfish discovery and raw API access.
- System, chassis, manager, firmware, storage, power, thermal, sensor, log, and network inventory.
- CIMC policy modules for BIOS, boot, local users, NTP, SNMP, syslog, virtual media, certificates, firmware, storage, and related OEM actions.

## Key Paths

- `plugins/modules/cimc_*.py`: source modules.
- `plugins/module_utils/cimc.py`: shared Redfish helper.
- `collections/ansible_collections/cisco/cimc`: local collection mount for `cisco.cimc`.
- `examples/`: live and smoke-test playbooks.
- `docs/module_quickstart.md`: local usage guide.
- `docs/module_reference.md`: implemented module catalog.
- `tests/`: unit tests.

## Local Use

```bash
ANSIBLE_CONFIG="$PWD/ansible.cfg" ansible-doc cisco.cimc.cimc_firmware_info
ANSIBLE_CONFIG="$PWD/ansible.cfg" ansible-playbook -i examples/localhost_inventory.ini examples/smoke_test_firmware_info.yml
```

Run unit tests with the Python interpreter that provides Ansible:

```bash
PYTHONPATH="$PWD/collections" /usr/local/Cellar/ansible/13.3.0/libexec/bin/python tests/run_unit_tests.py
```
