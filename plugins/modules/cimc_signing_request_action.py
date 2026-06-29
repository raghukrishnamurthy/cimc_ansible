# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_signing_request_action
short_description: Submit Cisco CIMC OEM signing requests
description:
  - Wraps the Cisco OEM C(SigningRequest) action on the CIMC manager.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  manager_id:
    description:
      - Redfish manager identifier.
    type: str
    default: CIMC
  hash_to_sign:
    description:
      - Base64 encoded hash or data blob to sign.
    type: str
  request_id:
    description:
      - Request identifier to embed in the signing workflow.
    type: str
  requested_signature_algorithm:
    description:
      - Requested signing algorithm.
    type: str
  payload:
    description:
      - Full raw payload. When provided, it may supplement or override the named fields.
    type: dict
author:
  - OpenAI Codex
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, merge_desired, strip_none


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        manager_id=dict(type="str", default="CIMC"),
        hash_to_sign=dict(type="str"),
        request_id=dict(type="str"),
        requested_signature_algorithm=dict(type="str"),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(argument_spec=argument_spec, supports_check_mode=True)
    client = RedfishClient(module)

    desired = strip_none(
        {
            "HashToSign": module.params.get("hash_to_sign"),
            "RequestID": module.params.get("request_id"),
            "RequestedSignatureAlgorithm": module.params.get("requested_signature_algorithm"),
        }
    )
    if module.params.get("payload"):
        desired = merge_desired(desired, module.params["payload"])

    if not desired:
        module.fail_json(msg="At least one signing request field or payload must be provided")

    if module.check_mode:
        module.exit_json(changed=True, desired=desired, skipped_request=True)

    path = "/redfish/v1/Managers/{0}/Actions/Oem/CiscoUCSExtensions.SigningRequest".format(module.params["manager_id"])
    response = client.request("POST", path, payload=desired)
    module.exit_json(changed=True, response=response, desired=desired)


if __name__ == "__main__":
    main()
