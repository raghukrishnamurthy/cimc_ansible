# -*- coding: utf-8 -*-

# Copyright: (c) 2026, OpenAI
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type


class ModuleDocFragment(object):
    DOCUMENTATION = r"""
options:
  baseuri:
    description:
      - Base URI or hostname for the Cisco CIMC Redfish service.
      - Examples include C(https://10.10.10.10) and C(10.10.10.10).
    type: str
    required: true
  username:
    description:
      - Username for basic authentication.
    type: str
  password:
    description:
      - Password for basic authentication.
    type: str
    no_log: true
  auth_token:
    description:
      - Existing Redfish authentication token.
    type: str
    no_log: true
  validate_certs:
    description:
      - Whether to validate TLS certificates.
    type: bool
    default: false
  timeout:
    description:
      - Timeout in seconds for Redfish HTTP requests.
    type: int
    default: 30
  resource_id:
    description:
      - Optional Redfish resource identifier, such as C(CIMC) or a system ID.
    type: str
"""
