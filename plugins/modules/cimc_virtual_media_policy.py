# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_virtual_media_policy
short_description: Manage virtual media on Cisco CIMC
description:
  - Inserts or ejects virtual media on a CIMC manager.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  state:
    description:
      - Desired media state.
    type: str
    choices: [inserted, ejected]
    default: inserted
  manager_id:
    description:
      - Manager identifier.
    type: str
    default: CIMC
  media_id:
    description:
      - Virtual media device identifier.
    type: str
    required: true
  image:
    description:
      - Remote image URI for insertion.
      - If C(transfer_protocol_type) is provided and the value does not already
        include C(://), the module prefixes the matching scheme automatically.
    type: str
  remote_username:
    description:
      - Remote share username for insertion.
    type: str
  remote_password:
    description:
      - Remote share password for insertion.
    type: str
    no_log: true
  transfer_method:
    description:
      - Transfer method such as C(Stream) or C(Upload).
    type: str
  transfer_protocol_type:
    description:
      - Protocol type such as C(CIFS), C(HTTP), C(HTTPS), or C(NFS).
    type: str
  inserted:
    description:
      - Inserted flag for insert requests.
    type: bool
    default: true
  write_protected:
    description:
      - Write-protected flag when supported.
    type: bool
  payload:
    description:
      - Extra raw payload fields.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import (
    RedfishClient,
    get_common_argument_spec,
    normalize_virtual_media_image,
    strip_none,
    validate_virtual_media_params,
)


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        state=dict(type="str", choices=["inserted", "ejected"], default="inserted"),
        manager_id=dict(type="str", default="CIMC"),
        media_id=dict(type="str", required=True),
        image=dict(type="str"),
        remote_username=dict(type="str"),
        remote_password=dict(type="str", no_log=True),
        transfer_method=dict(type="str"),
        transfer_protocol_type=dict(type="str"),
        inserted=dict(type="bool", default=True),
        write_protected=dict(type="bool"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    validate_virtual_media_params(module, module.params)
    client = RedfishClient(module)
    base = "/redfish/v1/Managers/{0}/VirtualMedia/{1}/Actions/VirtualMedia".format(
        module.params["manager_id"], module.params["media_id"]
    )
    if module.check_mode:
        module.exit_json(changed=True, skipped_request=True)
    if module.params["state"] == "ejected":
        response = client.request("POST", base + ".EjectMedia", payload={})
    else:
        image = normalize_virtual_media_image(
            module.params.get("image"),
            module.params.get("transfer_protocol_type"),
        )
        payload = strip_none(
            {
                "Image": image,
                "UserName": module.params.get("remote_username"),
                "Password": module.params.get("remote_password"),
                "TransferMethod": module.params.get("transfer_method"),
                "TransferProtocolType": module.params.get("transfer_protocol_type"),
                "Inserted": module.params.get("inserted"),
                "WriteProtected": module.params.get("write_protected"),
            }
        )
        if module.params.get("payload"):
            payload.update(module.params["payload"])
        response = client.request("POST", base + ".InsertMedia", payload=payload)
    module.exit_json(changed=True, response=response)


if __name__ == "__main__":
    main()
