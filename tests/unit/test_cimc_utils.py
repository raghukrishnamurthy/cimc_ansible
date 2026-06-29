from ansible_collections.cisco.cimc.plugins.module_utils import cimc


def test_strip_none_removes_none_values():
    data = {
        "A": 1,
        "B": None,
        "C": {"D": None, "E": 2},
        "F": [1, None, {"G": None, "H": 3}],
    }
    assert cimc.strip_none(data) == {
        "A": 1,
        "C": {"E": 2},
        "F": [1, {"H": 3}],
    }


def test_is_subset_equal_for_nested_dicts():
    expected = {"SNMP": {"ProtocolEnabled": True, "Port": 161}}
    current = {"SNMP": {"ProtocolEnabled": True, "Port": 161, "EnableSNMPv3": True}, "Id": "x"}
    assert cimc.is_subset_equal(expected, current) is True


def test_merge_desired_overwrites_requested_fields_only():
    current = {"SNMP": {"ProtocolEnabled": False, "Port": 162}}
    desired = {"SNMP": {"ProtocolEnabled": True}}
    assert cimc.merge_desired(current, desired) == {"SNMP": {"ProtocolEnabled": True, "Port": 162}}


def test_find_task_uri_from_headers():
    response = {"headers": {"Location": "/redfish/v1/TaskService/Tasks/1"}, "json": None}
    assert cimc.find_task_uri(response) == "/redfish/v1/TaskService/Tasks/1"
