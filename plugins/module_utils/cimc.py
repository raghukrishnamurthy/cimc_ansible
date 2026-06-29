# -*- coding: utf-8 -*-

# Copyright: (c) 2026, OpenAI
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import base64
import copy
import json
import ssl

from ansible.module_utils.basic import missing_required_lib

try:
    from urllib.error import HTTPError, URLError
    from urllib.parse import urlencode, urlparse
    from urllib.request import Request, build_opener, HTTPSHandler
    HAS_URLLIB = True
    URLLIB_IMPORT_ERROR = None
except ImportError as exc:
    HAS_URLLIB = False
    URLLIB_IMPORT_ERROR = exc


def get_common_argument_spec():
    return dict(
        baseuri=dict(type="str", required=True),
        username=dict(type="str"),
        password=dict(type="str", no_log=True),
        auth_token=dict(type="str", no_log=True),
        validate_certs=dict(type="bool", default=False),
        timeout=dict(type="int", default=30),
        resource_id=dict(type="str"),
    )


def ensure_urllib(module):
    if not HAS_URLLIB:
        module.fail_json(msg=missing_required_lib("urllib"), exception=URLLIB_IMPORT_ERROR)


def normalize_baseuri(baseuri):
    parsed = urlparse(baseuri)
    if not parsed.scheme:
        return "https://{0}".format(baseuri.rstrip("/"))
    return baseuri.rstrip("/")


def join_redfish_path(path):
    if path.startswith("http://") or path.startswith("https://"):
        return path
    if not path.startswith("/"):
        path = "/" + path
    return path


def strip_none(value):
    if isinstance(value, dict):
        return {k: strip_none(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [strip_none(v) for v in value if v is not None]
    return value


def is_subset_equal(expected, current):
    expected = strip_none(expected)
    if isinstance(expected, dict):
        if not isinstance(current, dict):
            return False
        for key, value in expected.items():
            if key not in current or not is_subset_equal(value, current.get(key)):
                return False
        return True
    if isinstance(expected, list):
        if not isinstance(current, list) or len(expected) != len(current):
            return False
        for index, item in enumerate(expected):
            if not is_subset_equal(item, current[index]):
                return False
        return True
    return expected == current


def merge_desired(current, desired):
    if isinstance(current, dict) and isinstance(desired, dict):
        merged = copy.deepcopy(current)
        for key, value in desired.items():
            merged[key] = merge_desired(current.get(key), value)
        return merged
    return copy.deepcopy(desired)


def ensure_dict_of_strings(module, value, field_name):
    if not isinstance(value, dict):
        module.fail_json(msg="{0} must be a dictionary".format(field_name))
    for key, item in value.items():
        if not isinstance(key, str):
            module.fail_json(msg="{0} keys must be strings".format(field_name))
        if not isinstance(item, str):
            module.fail_json(msg="{0}.{1} must be a string".format(field_name, key))


def ensure_list_of_dicts(module, value, field_name):
    if not isinstance(value, list):
        module.fail_json(msg="{0} must be a list".format(field_name))
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            module.fail_json(msg="{0}[{1}] must be a dictionary".format(field_name, index))


def validate_bios_attributes(module, attributes):
    ensure_dict_of_strings(module, attributes, "attributes")
    for key, value in attributes.items():
        if not key.strip():
            module.fail_json(msg="attributes contains an empty BIOS token name")
        if len(value) == 0:
            module.fail_json(msg="attributes.{0} must not be empty".format(key))


def validate_storage_payload(module, payload):
    if not isinstance(payload, dict):
        module.fail_json(msg="payload must be a dictionary")
    if "Drives" in payload and not isinstance(payload["Drives"], list):
        module.fail_json(msg="payload.Drives must be a list when provided")
    if "Links" in payload and not isinstance(payload["Links"], dict):
        module.fail_json(msg="payload.Links must be a dictionary when provided")


def validate_virtual_media_params(module, params):
    if params["state"] == "inserted" and not params.get("image"):
        module.fail_json(msg="image is required when state=inserted")


def normalize_virtual_media_image(image, transfer_protocol_type=None):
    if not image or "://" in image:
        return image

    protocol = (transfer_protocol_type or "").strip().lower()
    if protocol in ("nfs", "http", "https", "cifs"):
        return "{0}://{1}".format(protocol, image.lstrip("/"))
    return image


def find_task_uri(response):
    headers = response.get("headers") or {}
    body = response.get("json") or {}

    for key in ("Location", "location"):
        if headers.get(key):
            return headers[key]

    if isinstance(body, dict):
        if "@odata.id" in body and "TaskService" in body["@odata.id"]:
            return body["@odata.id"]
        if "Id" in body and body.get("@odata.type", "").startswith("#Task."):
            return body.get("@odata.id")
    return None


class RedfishClient(object):
    def __init__(self, module):
        ensure_urllib(module)
        self.module = module
        self.baseuri = normalize_baseuri(module.params["baseuri"])
        self.username = module.params.get("username")
        self.password = module.params.get("password")
        self.auth_token = module.params.get("auth_token")
        self.validate_certs = module.params["validate_certs"]
        self.timeout = module.params["timeout"]
        self.opener = build_opener(HTTPSHandler(context=self._ssl_context()))

    def _ssl_context(self):
        if self.validate_certs:
            return ssl.create_default_context()
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx

    def build_url(self, path, query=None):
        if path.startswith("http://") or path.startswith("https://"):
            url = path
        else:
            url = self.baseuri + join_redfish_path(path)
        if query:
            url = "{0}?{1}".format(url, urlencode(query, doseq=True))
        return url

    def default_headers(self):
        headers = {
            "Accept": "application/json",
        }
        if self.auth_token:
            headers["X-Auth-Token"] = self.auth_token
        elif self.username is not None and self.password is not None:
            token = base64.b64encode(
                "{0}:{1}".format(self.username, self.password).encode("utf-8")
            ).decode("ascii")
            headers["Authorization"] = "Basic {0}".format(token)
        return headers

    def request(self, method, path, payload=None, query=None, headers=None):
        req_headers = self.default_headers()
        if headers:
            req_headers.update(headers)

        data = None
        if payload is not None:
            req_headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")

        request = Request(
            self.build_url(path, query=query),
            data=data,
            headers=req_headers,
            method=method.upper(),
        )

        try:
            response = self.opener.open(request, timeout=self.timeout)
            raw = response.read()
            text = raw.decode("utf-8") if raw else ""
            return {
                "status": getattr(response, "status", response.getcode()),
                "headers": dict(response.headers.items()),
                "json": _decode_json(text),
                "text": text,
                "url": response.geturl(),
            }
        except HTTPError as exc:
            text = exc.read().decode("utf-8", errors="replace")
            self.module.fail_json(
                msg="Redfish request failed",
                status=exc.code,
                method=method.upper(),
                url=request.full_url,
                response_text=text,
                response_json=_decode_json(text),
            )
        except URLError as exc:
            self.module.fail_json(
                msg="Unable to connect to Redfish service",
                error=str(exc),
                method=method.upper(),
                url=request.full_url,
            )

    def request_optional(self, method, path, payload=None, query=None, headers=None, allowed_statuses=None):
        allowed_statuses = allowed_statuses or [404]
        req_headers = self.default_headers()
        if headers:
            req_headers.update(headers)

        data = None
        if payload is not None:
            req_headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")

        request = Request(
            self.build_url(path, query=query),
            data=data,
            headers=req_headers,
            method=method.upper(),
        )

        try:
            response = self.opener.open(request, timeout=self.timeout)
            raw = response.read()
            text = raw.decode("utf-8") if raw else ""
            return {
                "status": getattr(response, "status", response.getcode()),
                "headers": dict(response.headers.items()),
                "json": _decode_json(text),
                "text": text,
                "url": response.geturl(),
            }
        except HTTPError as exc:
            text = exc.read().decode("utf-8", errors="replace")
            if exc.code in allowed_statuses:
                return {
                    "status": exc.code,
                    "headers": dict(exc.headers.items()) if exc.headers else {},
                    "json": _decode_json(text),
                    "text": text,
                    "url": request.full_url,
                }
            self.module.fail_json(
                msg="Redfish request failed",
                status=exc.code,
                method=method.upper(),
                url=request.full_url,
                response_text=text,
                response_json=_decode_json(text),
            )
        except URLError as exc:
            self.module.fail_json(
                msg="Unable to connect to Redfish service",
                error=str(exc),
                method=method.upper(),
                url=request.full_url,
            )

    def get_json(self, path, query=None):
        return self.request("GET", path, query=query).get("json")

    def get_json_optional(self, path, query=None, allowed_statuses=None):
        return self.request_optional("GET", path, query=query, allowed_statuses=allowed_statuses).get("json")

    def first_existing_json(self, paths, query=None, allowed_statuses=None):
        for path in paths:
            body = self.get_json_optional(path, query=query, allowed_statuses=allowed_statuses)
            if body is not None:
                return body, path
        return None, None

    def patch_if_needed(self, path, desired, current=None):
        desired = strip_none(desired)
        if current is None:
            current = self.get_json(path) or {}
        if is_subset_equal(desired, current):
            return {"changed": False, "current": current, "desired": desired}
        response = self.request("PATCH", path, payload=desired)
        return {"changed": True, "current": current, "desired": desired, "response": response}

    def collection_members(self, collection_path):
        collection = self.get_json(collection_path) or {}
        members = collection.get("Members", [])
        expanded = []
        for member in members:
            if not isinstance(member, dict) or "@odata.id" not in member:
                continue
            body = self.get_json(member["@odata.id"]) or {}
            expanded.append(body)
        return collection, expanded

    def collection_members_optional(self, collection_path):
        collection = self.get_json_optional(collection_path)
        if not isinstance(collection, dict):
            return collection, []
        members = collection.get("Members", [])
        expanded = []
        for member in members:
            if not isinstance(member, dict) or "@odata.id" not in member:
                continue
            body = self.get_json_optional(member["@odata.id"])
            if isinstance(body, dict):
                expanded.append(body)
        return collection, expanded


def _decode_json(text):
    if not text:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None
