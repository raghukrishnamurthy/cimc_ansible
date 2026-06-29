# CIMC Ansible Module Quickstart

This quickstart shows how to use the local `cisco.cimc` collection and which modules to reach for first.

## Collection Name

Use the modules as:

```yaml
cisco.cimc.<module_name>
```

Examples:

- `cisco.cimc.cimc_system_info`
- `cisco.cimc.cimc_bios_policy_info`
- `cisco.cimc.cimc_power_action`

## Common Arguments

Most modules share these connection arguments:

```yaml
baseuri: "{{ cimc_baseuri }}"
username: "{{ cimc_username }}"
password: "{{ cimc_password }}"
validate_certs: false
timeout: 30
```

Common resource identifiers:

- `system_id`: usually the server serial-like Redfish system id
- `manager_id`: usually `CIMC`
- `chassis_id`: usually `1`

## Discover Real Resource IDs

On CIMC, the real `system_id` is often not `1`.

Start with:

```bash
ANSIBLE_CONFIG="$PWD/ansible.cfg" \
ansible-playbook -i examples/localhost_inventory.ini examples/live_redfish_discovery.yml \
  -e cimc_baseuri=10.29.135.108 \
  -e cimc_username=admin \
  -e 'cimc_password=REDACTED'
```

Or cache the discovery output:

```bash
ANSIBLE_CONFIG="$PWD/ansible.cfg" \
ansible-playbook -i examples/localhost_inventory.ini examples/cache_redfish_discovery.yml \
  -e cimc_baseuri=10.29.135.108 \
  -e cimc_username=admin \
  -e 'cimc_password=REDACTED'
```

## First Modules To Use

### System inventory

```yaml
- name: Collect system inventory
  cisco.cimc.cimc_system_info:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    system_id: "{{ cimc_system_id }}"
  register: cimc_system
```

Returns:

- `system`
- `summary`
- expanded BIOS, boot, processor, and memory details when available

### BIOS settings

```yaml
- name: Read BIOS settings
  cisco.cimc.cimc_bios_policy_info:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    system_id: "{{ cimc_system_id }}"
  register: cimc_bios
```

Use this for:

- `bios.Attributes`
- `bios.AttributeRegistry`
- `bios.Actions["#Bios.ResetBios"]`

### Power state

Use `cimc_system_info` for server `PowerState`.

Use `cimc_power_info` for chassis power resources:

```yaml
- name: Read chassis power resources
  cisco.cimc.cimc_power_info:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    chassis_id: "1"
  register: cimc_power
```

### Power actions

```yaml
- name: Power on the server
  cisco.cimc.cimc_power_action:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    system_id: "{{ cimc_system_id }}"
    reset_type: On
```

Useful reset types:

- `On`
- `ForceOff`
- `GracefulShutdown`
- `ForceRestart`
- `GracefulRestart`

### Virtual media

Read virtual media state:

```yaml
- name: Read virtual media inventory
  cisco.cimc.cimc_virtual_media_policy_info:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    manager_id: CIMC
  register: cimc_vmedia
```

Insert an ISO:

```yaml
- name: Insert ISO over NFS
  cisco.cimc.cimc_virtual_media_policy:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    manager_id: CIMC
    media_id: "0"
    state: inserted
    image: 10.193.167.6/exports/vms/ubuntu.iso
    transfer_protocol_type: NFS
    transfer_method: Stream
    write_protected: true
```

Note:

- the module now normalizes NFS paths automatically to `nfs://...` before sending the request
- use `remote_username` and `remote_password` only for share credentials, not CIMC login

## Manager Services

The broad manager-service module is:

```yaml
- name: Configure manager access services
  cisco.cimc.cimc_imc_access_policy:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    https:
      ProtocolEnabled: true
      Port: 443
    ssh:
      ProtocolEnabled: true
      Port: 22
```

Focused modules also exist for:

- `cimc_ntp_policy`
- `cimc_snmp_policy`
- `cimc_syslog_policy`
- `cimc_event_subscription`

## Storage

```yaml
- name: Read storage inventory
  cisco.cimc.cimc_storage_info:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    validate_certs: false
    system_id: "{{ cimc_system_id }}"
    expand: true
  register: cimc_storage
```

Useful output:

- `storage`
- `summary.controller_count`
- `summary.drive_count`
- `summary.volume_count`
- per-controller `summary.controllers`

## Raw Escape Hatch

For resources not yet covered by a dedicated module:

```yaml
- name: Query an arbitrary Redfish URI
  cisco.cimc.cimc_rest_api:
    baseuri: "{{ cimc_baseuri }}"
    username: "{{ cimc_username }}"
    password: "{{ cimc_password }}"
    path: /redfish/v1
```

Use this when:

- you are exploring a new OEM URI
- a dedicated module does not exist yet
- you need a short-term workaround before adding a new module

## Helpful Example Playbooks

Existing reusable examples in this repo:

- `examples/live_redfish_discovery.yml`
- `examples/cache_redfish_discovery.yml`
- `examples/live_system_inventory.yml`
- `examples/live_storage_inventory.yml`
- `examples/live_network_adapter_inventory.yml`
- `examples/live_power_status.yml`
- `examples/live_power_action.yml`
- `examples/live_virtual_media_info.yml`
- `examples/live_virtual_media_action.yml`
- `examples/live_bios_info.yml`

## Recommended Workflow

1. discover the real Redfish ids
2. use `*_info` modules first
3. confirm returned shapes on the target platform
4. apply `config` or `action` modules
5. verify final state with the matching `*_info` module
