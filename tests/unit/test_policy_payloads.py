import importlib.util
from pathlib import Path


ROOT = Path("/Users/rkrishn2/Documents/New project 7/plugins/modules")


def load_module(name):
    module_path = ROOT / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_imc_access_policy_build_desired():
    mod = load_module("cimc_imc_access_policy")
    desired = mod.build_desired(
        {
            "http": {"ProtocolEnabled": False, "Port": 80},
            "https": {"ProtocolEnabled": True, "Port": 443},
            "ssh": None,
            "kvmip": None,
            "virtual_media": None,
            "ipmi": {"ProtocolEnabled": True},
            "ntp": {"ProtocolEnabled": True, "NTPServers": ["1.1.1.1"]},
            "snmp": None,
            "ssh_timeout": 1800,
            "ipmi_over_lan": {"PrivilegeLevelLimit": "Admin"},
            "kvm_configuration": None,
            "snmp_input_engine_id": None,
        }
    )
    assert desired["HTTP"]["Port"] == 80
    assert desired["HTTPS"]["ProtocolEnabled"] is True
    assert desired["Oem"]["Cisco"]["SSHTimeout"] == 1800


def test_snmp_policy_build_desired():
    mod = load_module("cimc_snmp_policy")
    desired = mod.build_desired(
        {
            "enabled": True,
            "port": 161,
            "community_strings": [{"AccessMode": "Full", "CommunityString": "public"}],
            "enable_snmp_v1": False,
            "enable_snmp_v2c": False,
            "enable_snmp_v3": True,
            "snmp_input_engine_id": "1234",
        }
    )
    assert desired["SNMP"]["EnableSNMPv3"] is True
    assert desired["Oem"]["Cisco"]["SNMPInputEngineId"] == "1234"


def test_certificate_replace_payload():
    mod = load_module("cimc_certificate_management_policy")
    payload = mod.build_replace_payload(
        {
            "certificate_uri": "/redfish/v1/Managers/CIMC/NetworkProtocol/HTTPS/Certificates/1",
            "certificate_type": "PEM",
            "certificate_string": "-----BEGIN CERTIFICATE-----abc",
            "payload": None,
        }
    )
    assert payload["CertificateType"] == "PEM"
    assert payload["CertificateUri"].endswith("/1")
