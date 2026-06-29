from ansible_collections.cisco.cimc.plugins.module_utils import cimc


class DummyModule:
    def fail_json(self, **kwargs):
        raise RuntimeError(kwargs["msg"])


def test_validate_bios_attributes_accepts_string_values():
    cimc.validate_bios_attributes(DummyModule(), {"QuietBoot": "Enabled", "BootOptionRetry": "1"})


def test_validate_storage_payload_rejects_bad_drives_shape():
    try:
        cimc.validate_storage_payload(DummyModule(), {"Drives": "not-a-list"})
    except RuntimeError as exc:
        assert "payload.Drives" in str(exc)
    else:
        raise AssertionError("expected validation failure")


def test_normalize_virtual_media_image_prefixes_nfs_scheme():
    assert (
        cimc.normalize_virtual_media_image(
            "10.193.167.6/exports/vms/ubuntu.iso",
            "NFS",
        )
        == "nfs://10.193.167.6/exports/vms/ubuntu.iso"
    )


def test_normalize_virtual_media_image_keeps_existing_scheme():
    assert (
        cimc.normalize_virtual_media_image(
            "https://example.invalid/ubuntu.iso",
            "HTTPS",
        )
        == "https://example.invalid/ubuntu.iso"
    )
