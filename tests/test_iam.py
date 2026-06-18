import pytest
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


class TestIAMRoles:
    """Test IAM role definitions and permission logic."""

    def test_iam_roles_exist(self):
        from storage_manager import IAM_ROLES
        assert "Admin" in IAM_ROLES
        assert "Developer" in IAM_ROLES
        assert "ReadOnly" in IAM_ROLES

    def test_admin_has_all_permissions(self):
        from storage_manager import IAM_ROLES
        admin = IAM_ROLES["Admin"]
        assert all(admin.values()), "Admin should have all permissions True"

    def test_readonly_cannot_write(self):
        from storage_manager import IAM_ROLES
        ro = IAM_ROLES["ReadOnly"]
        assert ro["can_create_bucket"] is False
        assert ro["can_delete_bucket"] is False
        assert ro["can_upload"] is False
        assert ro["can_delete_object"] is False

    def test_readonly_can_read(self):
        from storage_manager import IAM_ROLES
        ro = IAM_ROLES["ReadOnly"]
        assert ro["can_list"] is True
        assert ro["can_download"] is True

    def test_developer_can_upload_not_delete_bucket(self):
        from storage_manager import IAM_ROLES
        dev = IAM_ROLES["Developer"]
        assert dev["can_upload"] is True
        assert dev["can_delete_bucket"] is False

    def test_all_roles_have_same_permission_keys(self):
        from storage_manager import IAM_ROLES
        key_sets = [set(role.keys()) for role in IAM_ROLES.values()]
        assert all(k == key_sets[0] for k in key_sets), "All roles must have identical permission keys"


class TestIAMPolicyFiles:
    """Test IAM policy JSON files are valid and complete."""

    POLICY_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "iam_policies")

    def test_all_policy_files_exist(self):
        for fname in ["admin_policy.json", "developer_policy.json", "readonly_policy.json"]:
            assert os.path.exists(os.path.join(self.POLICY_DIR, fname)), f"{fname} not found"

    def test_policy_files_are_valid_json(self):
        for fname in ["admin_policy.json", "developer_policy.json", "readonly_policy.json"]:
            with open(os.path.join(self.POLICY_DIR, fname)) as f:
                data = json.load(f)
            assert isinstance(data, dict), f"{fname} must be a JSON object"

    def test_policy_files_have_statement(self):
        for fname in ["admin_policy.json", "developer_policy.json", "readonly_policy.json"]:
            with open(os.path.join(self.POLICY_DIR, fname)) as f:
                data = json.load(f)
            assert "Statement" in data, f"{fname} must contain 'Statement' key"


class TestMinIOConnectionMock:
    """Test connection helper without requiring live MinIO."""

    def test_check_minio_returns_bool(self):
        from storage_manager import check_minio_connection
        result = check_minio_connection()
        assert isinstance(result, bool)

    def test_storage_manager_importable(self):
        """Ensure storage_manager module loads without errors."""
        import storage_manager
        assert hasattr(storage_manager, "IAM_ROLES")
        assert hasattr(storage_manager, "check_minio_connection")
        assert hasattr(storage_manager, "list_buckets")
