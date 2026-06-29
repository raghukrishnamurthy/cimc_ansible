# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: cimc_certificate_management_policy
short_description: Manage certificates and certificate actions on Cisco CIMC
description:
  - Wraps common certificate workflows exposed by CIMC Redfish CertificateService and certificate resources.
  - Supports generating CSRs, replacing certificates, and triggering rekey or renew on a target certificate resource.
extends_documentation_fragment:
  - cisco.cimc.cimc
options:
  command:
    description:
      - Certificate workflow to execute.
    type: str
    choices: [generate_csr, replace_certificate, rekey, renew]
    required: true
  certificate_uri:
    description:
      - Target certificate URI for replace, rekey, or renew operations.
    type: str
  certificate_string:
    description:
      - PEM certificate string for replacement.
    type: str
  certificate_type:
    description:
      - Certificate format.
    type: str
    default: PEM
  common_name:
    description:
      - CSR common name.
    type: str
  organization:
    description:
      - CSR organization.
    type: str
  organizational_unit:
    description:
      - CSR organizational unit.
    type: str
  city:
    description:
      - CSR city.
    type: str
  state_name:
    description:
      - CSR state or province.
    type: str
  country:
    description:
      - CSR country code.
    type: str
  email:
    description:
      - CSR email address.
    type: str
  alternative_names:
    description:
      - CSR alternative names.
    type: list
    elements: str
  key_pair_algorithm:
    description:
      - CSR key pair algorithm.
    type: str
  key_bit_length:
    description:
      - CSR key bit length.
    type: int
  key_curve_id:
    description:
      - CSR curve identifier.
    type: str
  challenge_password:
    description:
      - CSR challenge password.
    type: str
    no_log: true
  payload:
    description:
      - Extra raw fields to merge into the request.
    type: dict
author:
  - OpenAI Codex
"""

EXAMPLES = r"""
- name: Generate a CSR for the HTTPS certificate
  cisco.cimc.cimc_certificate_management_policy:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    command: generate_csr
    certificate_uri: /redfish/v1/Managers/CIMC/NetworkProtocol/HTTPS/Certificates/1
    common_name: cimc.example.com
    organization: Example
    country: US

- name: Replace the HTTPS certificate
  cisco.cimc.cimc_certificate_management_policy:
    baseuri: "{{ cimc_host }}"
    username: "{{ cimc_user }}"
    password: "{{ cimc_password }}"
    command: replace_certificate
    certificate_uri: /redfish/v1/Managers/CIMC/NetworkProtocol/HTTPS/Certificates/1
    certificate_string: "{{ lookup('file', 'server.pem') }}"
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.cisco.cimc.plugins.module_utils.cimc import RedfishClient, get_common_argument_spec, strip_none


def main():
    argument_spec = get_common_argument_spec()
    argument_spec.update(
        command=dict(type="str", choices=["generate_csr", "replace_certificate", "rekey", "renew"], required=True),
        certificate_uri=dict(type="str"),
        certificate_string=dict(type="str", no_log=True),
        certificate_type=dict(type="str", default="PEM"),
        common_name=dict(type="str"),
        organization=dict(type="str"),
        organizational_unit=dict(type="str"),
        city=dict(type="str"),
        state_name=dict(type="str"),
        country=dict(type="str"),
        email=dict(type="str"),
        alternative_names=dict(type="list", elements="str"),
        key_pair_algorithm=dict(type="str"),
        key_bit_length=dict(type="int"),
        key_curve_id=dict(type="str"),
        challenge_password=dict(type="str", no_log=True),
        payload=dict(type="dict"),
    )
    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True,
        required_if=[
            ("command", "generate_csr", ["certificate_uri", "common_name"]),
            ("command", "replace_certificate", ["certificate_uri", "certificate_string"]),
            ("command", "rekey", ["certificate_uri"]),
            ("command", "renew", ["certificate_uri"]),
        ],
    )
    client = RedfishClient(module)

    command = module.params["command"]
    if module.check_mode:
        module.exit_json(changed=True, command=command, skipped_request=True)

    if command == "generate_csr":
        path = "/redfish/v1/CertificateService/Actions/CertificateService.GenerateCSR"
        payload = build_csr_payload(module.params)
        response = client.request("POST", path, payload=payload)
    elif command == "replace_certificate":
        path = "/redfish/v1/CertificateService/Actions/CertificateService.ReplaceCertificate"
        payload = build_replace_payload(module.params)
        response = client.request("POST", path, payload=payload)
    elif command == "rekey":
        path = "/redfish/v1/Certificate/Actions/Rekey"
        payload = {"CertificateUri": module.params["certificate_uri"]}
        if module.params.get("payload"):
            payload.update(module.params["payload"])
        response = client.request("POST", path, payload=payload)
    else:
        path = "/redfish/v1/Certificate/Actions/Renew"
        payload = {"CertificateUri": module.params["certificate_uri"]}
        if module.params.get("payload"):
            payload.update(module.params["payload"])
        response = client.request("POST", path, payload=payload)

    module.exit_json(changed=True, command=command, response=response)


def build_csr_payload(params):
    payload = {
        "CertificateCollection": [params["certificate_uri"]],
        "CommonName": params.get("common_name"),
        "Organization": params.get("organization"),
        "OrganizationalUnit": params.get("organizational_unit"),
        "City": params.get("city"),
        "State": params.get("state_name"),
        "Country": params.get("country"),
        "Email": params.get("email"),
        "AlternativeNames": params.get("alternative_names"),
        "KeyPairAlgorithm": params.get("key_pair_algorithm"),
        "KeyBitLength": params.get("key_bit_length"),
        "KeyCurveId": params.get("key_curve_id"),
        "ChallengePassword": params.get("challenge_password"),
    }
    if params.get("payload"):
        payload.update(params["payload"])
    return strip_none(payload)


def build_replace_payload(params):
    payload = {
        "CertificateUri": params["certificate_uri"],
        "CertificateType": params["certificate_type"],
        "CertificateString": params["certificate_string"],
    }
    if params.get("payload"):
        payload.update(params["payload"])
    return strip_none(payload)


if __name__ == "__main__":
    main()
