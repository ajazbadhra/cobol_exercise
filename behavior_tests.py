"""
Comprehensive test suite for User Management System behavior validation.
Tests that any Python implementation preserves exact COBOL behavior.
"""

import unittest
from typing import Protocol, Tuple, Optional, List


class UserManagementSystem(Protocol):
    """Protocol defining the interface any implementation must provide."""

    def register_user(self, username: str, password: str) -> Tuple[bool, str]:
        """Register a new user. Returns (success, message)."""
        ...

    def login(self, username: str, password: str) -> Tuple[bool, Optional[int], str]:
        """Login user. Returns (success, token, message)."""
        ...

    def change_password(self, token: int, old_password: str, new_password: str) -> Tuple[bool, str]:
        """Change password. Returns (success, message)."""
        ...

    def reset(self) -> None:
        """Reset system to initial state."""
        ...

    def get_user_count(self) -> int:
        """Get current user count."""
        ...

    def get_session_count(self) -> int:
        """Get current session count."""
        ...


class TestUserRegistration(unittest.TestCase):
    """Test user registration functionality."""

    def setUp(self):
        """Set up test fixture - override in subclass."""
        self.system: UserManagementSystem = None

    def test_register_user_successfully(self):
        """✅ Register user successfully"""
        success, msg = self.system.register_user("alice", "password123")
        self.assertTrue(success)
        self.assertEqual(msg, "SUCCESS: USER REGISTERED!")
        self.assertEqual(self.system.get_user_count(), 1)

    def test_register_multiple_users(self):
        """✅ Register multiple users successfully"""
        for i in range(5):
            success, msg = self.system.register_user(f"user{i}", f"pass{i}")
            self.assertTrue(success)
            self.assertEqual(msg, "SUCCESS: USER REGISTERED!")
        self.assertEqual(self.system.get_user_count(), 5)

    def test_reject_duplicate_username(self):
        """✅ Reject duplicate username"""
        self.system.register_user("alice", "password123")
        success, msg = self.system.register_user("alice", "different_pass")
        self.assertFalse(success)
        self.assertEqual(msg, "ERROR: USERNAME ALREADY EXISTS!")
        self.assertEqual(self.system.get_user_count(), 1)

    def test_reject_when_database_full(self):
        """✅ Reject when DB full (100 users)"""
        # Register 100 users
        for i in range(100):
            success, msg = self.system.register_user(f"user{i:03d}", f"pass{i}")
            self.assertTrue(success, f"Failed to register user {i}")

        self.assertEqual(self.system.get_user_count(), 100)

        # Try to register 101st user
        success, msg = self.system.register_user("user101", "pass101")
        self.assertFalse(success)
        self.assertEqual(msg, "ERROR: USER DATABASE FULL!")
        self.assertEqual(self.system.get_user_count(), 100)

    def test_case_sensitive_usernames(self):
        """Usernames should be case-sensitive"""
        self.system.register_user("Alice", "pass1")
        success, msg = self.system.register_user("alice", "pass2")
        # Should succeed because "Alice" != "alice"
        self.assertTrue(success)
        self.assertEqual(self.system.get_user_count(), 2)

    def test_username_with_spaces(self):
        """Handle usernames with spaces (space-padded to 20 chars)"""
        success, msg = self.system.register_user("user name", "password")
        self.assertTrue(success)

        # Same username should be rejected
        success, msg = self.system.register_user("user name", "other")
        self.assertFalse(success)
        self.assertEqual(msg, "ERROR: USERNAME ALREADY EXISTS!")


class TestUserLogin(unittest.TestCase):
    """Test user login functionality."""

    def setUp(self):
        """Set up test fixture - override in subclass."""
        self.system: UserManagementSystem = None

    def test_login_with_valid_credentials(self):
        """✅ Login with valid credentials"""
        self.system.register_user("alice", "password123")
        success, token, msg = self.system.login("alice", "password123")
        self.assertTrue(success)
        self.assertIsNotNone(token)
        self.assertGreaterEqual(token, 100000)
        self.assertLessEqual(token, 999999)
        self.assertEqual(msg, "SUCCESS: LOGIN APPROVED")
        self.assertEqual(self.system.get_session_count(), 1)

    def test_reject_invalid_username(self):
        """✅ Reject invalid username"""
        self.system.register_user("alice", "password123")
        success, token, msg = self.system.login("bob", "password123")
        self.assertFalse(success)
        self.assertIsNone(token)
        self.assertEqual(msg, "ERROR: INVALID CREDENTIALS!")
        self.assertEqual(self.system.get_session_count(), 0)

    def test_reject_invalid_password(self):
        """✅ Reject invalid password"""
        self.system.register_user("alice", "password123")
        success, token, msg = self.system.login("alice", "wrongpassword")
        self.assertFalse(success)
        self.assertIsNone(token)
        self.assertEqual(msg, "ERROR: INVALID CREDENTIALS!")
        self.assertEqual(self.system.get_session_count(), 0)

    def test_generate_valid_session_token(self):
        """✅ Generate valid session token"""
        self.system.register_user("alice", "password123")
        success, token, msg = self.system.login("alice", "password123")
        self.assertTrue(success)
        self.assertIsNotNone(token)
        self.assertIsInstance(token, int)
        self.assertGreaterEqual(token, 100000)
        self.assertLessEqual(token, 999999)
        self.assertEqual(len(str(token)), 6)

    def test_token_maps_to_correct_user(self):
        """✅ Token maps to correct user"""
        self.system.register_user("alice", "pass1")
        self.system.register_user("bob", "pass2")

        success1, token1, _ = self.system.login("alice", "pass1")
        success2, token2, _ = self.system.login("bob", "pass2")

        self.assertTrue(success1)
        self.assertTrue(success2)
        self.assertNotEqual(token1, token2)  # Likely different (though not guaranteed)

    def test_handle_multiple_sessions(self):
        """✅ Handle multiple sessions"""
        self.system.register_user("alice", "password123")

        # Create multiple sessions for same user
        tokens = []
        for i in range(5):
            success, token, msg = self.system.login("alice", "password123")
            self.assertTrue(success)
            self.assertIsNotNone(token)
            tokens.append(token)

        self.assertEqual(self.system.get_session_count(), 5)

    def test_reject_when_session_table_full(self):
        """✅ Reject when session table full (50 sessions)"""
        # Register one user
        self.system.register_user("alice", "password123")

        # Create 50 sessions
        for i in range(50):
            success, token, msg = self.system.login("alice", "password123")
            self.assertTrue(success, f"Failed to create session {i+1}")
            self.assertIsNotNone(token)

        self.assertEqual(self.system.get_session_count(), 50)

        # Try to create 51st session
        success, token, msg = self.system.login("alice", "password123")
        self.assertFalse(success)
        self.assertIsNone(token)
        self.assertEqual(msg, "ERROR: SESSION TABLE FULL!")
        self.assertEqual(self.system.get_session_count(), 50)


class TestChangePassword(unittest.TestCase):
    """Test password change functionality."""

    def setUp(self):
        """Set up test fixture - override in subclass."""
        self.system: UserManagementSystem = None

    def test_change_password_with_valid_token(self):
        """✅ Change password with valid token + old password"""
        self.system.register_user("alice", "oldpass")
        success, token, _ = self.system.login("alice", "oldpass")

        success, msg = self.system.change_password(token, "oldpass", "newpass")
        self.assertTrue(success)
        self.assertEqual(msg, "SUCCESS: PASSWORD CHANGED!")

        # Verify new password works
        success, token2, _ = self.system.login("alice", "newpass")
        self.assertTrue(success)

        # Verify old password doesn't work
        success, token3, _ = self.system.login("alice", "oldpass")
        self.assertFalse(success)

    def test_reject_invalid_token(self):
        """✅ Reject invalid token"""
        self.system.register_user("alice", "password123")

        # Use invalid token
        success, msg = self.system.change_password(999999, "password123", "newpass")
        self.assertFalse(success)
        self.assertEqual(msg, "ERROR: INVALID SESSION TOKEN!")

    def test_reject_wrong_old_password(self):
        """✅ Reject wrong old password"""
        self.system.register_user("alice", "password123")
        success, token, _ = self.system.login("alice", "password123")

        # Use correct token but wrong old password
        success, msg = self.system.change_password(token, "wrongpass", "newpass")
        self.assertFalse(success)
        self.assertEqual(msg, "ERROR: OLD PASSWORD INCORRECT!")

        # Verify original password still works
        success, token2, _ = self.system.login("alice", "password123")
        self.assertTrue(success)

    def test_change_password_multiple_times(self):
        """Change password multiple times with same session"""
        self.system.register_user("alice", "pass1")
        success, token, _ = self.system.login("alice", "pass1")

        # First change
        success, msg = self.system.change_password(token, "pass1", "pass2")
        self.assertTrue(success)

        # Second change (token still valid)
        success, msg = self.system.change_password(token, "pass2", "pass3")
        self.assertTrue(success)

        # Verify final password works
        success, token2, _ = self.system.login("alice", "pass3")
        self.assertTrue(success)

    def test_session_from_different_user(self):
        """Session token is user-specific"""
        self.system.register_user("alice", "pass1")
        self.system.register_user("bob", "pass2")

        success, alice_token, _ = self.system.login("alice", "pass1")
        success, bob_token, _ = self.system.login("bob", "pass2")

        # Alice's token should only change Alice's password
        success, msg = self.system.change_password(alice_token, "pass1", "newpass1")
        self.assertTrue(success)

        # Bob's password should remain unchanged
        success, token, _ = self.system.login("bob", "pass2")
        self.assertTrue(success)


class TestIntegrationScenarios(unittest.TestCase):
    """Test complex multi-operation scenarios."""

    def setUp(self):
        """Set up test fixture - override in subclass."""
        self.system: UserManagementSystem = None

    def test_full_user_lifecycle(self):
        """Test complete user lifecycle: register -> login -> change password -> login"""
        # Register
        success, msg = self.system.register_user("alice", "initial_pass")
        self.assertTrue(success)

        # Login
        success, token, msg = self.system.login("alice", "initial_pass")
        self.assertTrue(success)
        self.assertIsNotNone(token)

        # Change password
        success, msg = self.system.change_password(token, "initial_pass", "new_pass")
        self.assertTrue(success)

        # Login with new password
        success, token2, msg = self.system.login("alice", "new_pass")
        self.assertTrue(success)
        self.assertIsNotNone(token2)

    def test_concurrent_sessions_password_change(self):
        """Multiple sessions, password change affects all future logins"""
        self.system.register_user("alice", "pass1")

        # Create multiple sessions
        success, token1, _ = self.system.login("alice", "pass1")
        success, token2, _ = self.system.login("alice", "pass1")
        self.assertEqual(self.system.get_session_count(), 2)

        # Change password using first session
        success, msg = self.system.change_password(token1, "pass1", "pass2")
        self.assertTrue(success)

        # Second session token should still work for password change
        success, msg = self.system.change_password(token2, "pass2", "pass3")
        self.assertTrue(success)

        # Login should require latest password
        success, token3, _ = self.system.login("alice", "pass3")
        self.assertTrue(success)

    def test_mixed_operations_stress(self):
        """Stress test with mixed operations"""
        # Register 10 users
        for i in range(10):
            success, _ = self.system.register_user(f"user{i}", f"pass{i}")
            self.assertTrue(success)

        # Login each user
        tokens = {}
        for i in range(10):
            success, token, _ = self.system.login(f"user{i}", f"pass{i}")
            self.assertTrue(success)
            tokens[f"user{i}"] = token

        # Change passwords for half the users
        for i in range(5):
            success, _ = self.system.change_password(tokens[f"user{i}"], f"pass{i}", f"newpass{i}")
            self.assertTrue(success)

        # Verify new passwords work
        for i in range(5):
            success, _, _ = self.system.login(f"user{i}", f"newpass{i}")
            self.assertTrue(success)

        # Verify unchanged passwords still work
        for i in range(5, 10):
            success, _, _ = self.system.login(f"user{i}", f"pass{i}")
            self.assertTrue(success)

    def test_boundary_conditions(self):
        """Test exact boundary: 100 users, 50 sessions"""
        # Fill user database to capacity
        for i in range(100):
            success, _ = self.system.register_user(f"u{i:03d}", f"p{i}")
            self.assertTrue(success)

        # 101st should fail
        success, msg = self.system.register_user("u100", "p100")
        self.assertFalse(success)
        self.assertEqual(msg, "ERROR: USER DATABASE FULL!")

        # Fill session table to capacity (using first user)
        for i in range(50):
            success, token, _ = self.system.login("u000", "p0")
            self.assertTrue(success)

        # 51st session should fail
        success, token, msg = self.system.login("u000", "p0")
        self.assertFalse(success)
        self.assertEqual(msg, "ERROR: SESSION TABLE FULL!")


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and special scenarios."""

    def setUp(self):
        """Set up test fixture - override in subclass."""
        self.system: UserManagementSystem = None

    def test_empty_username(self):
        """Test empty or whitespace username"""
        success, msg = self.system.register_user("", "password")
        # COBOL treats empty string as spaces - should succeed
        self.assertTrue(success)

    def test_empty_password(self):
        """Test empty password"""
        success, msg = self.system.register_user("alice", "")
        self.assertTrue(success)

        # Should be able to login with empty password
        success, token, _ = self.system.login("alice", "")
        self.assertTrue(success)

    def test_long_username(self):
        """Test username longer than 20 characters"""
        long_name = "a" * 30
        success, msg = self.system.register_user(long_name, "pass")
        # Should truncate to 20 chars
        self.assertTrue(success)

    def test_special_characters(self):
        """Test special characters in username/password"""
        special_chars = "!@#$%^&*()"
        success, msg = self.system.register_user(special_chars, special_chars)
        self.assertTrue(success)

        success, token, _ = self.system.login(special_chars, special_chars)
        self.assertTrue(success)

    def test_numeric_strings(self):
        """Test numeric strings as username/password"""
        success, msg = self.system.register_user("12345", "67890")
        self.assertTrue(success)

        success, token, _ = self.system.login("12345", "67890")
        self.assertTrue(success)


def create_test_suite(system_factory):
    """
    Create a test suite for a given system implementation.

    Args:
        system_factory: A callable that returns a fresh instance of UserManagementSystem

    Returns:
        unittest.TestSuite
    """
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Create test classes with the system factory
    test_classes = [
        TestUserRegistration,
        TestUserLogin,
        TestChangePassword,
        TestIntegrationScenarios,
        TestEdgeCases
    ]

    for test_class in test_classes:
        # Create a new class that overrides setUp
        class ConcreteTest(test_class):
            def setUp(self):
                self.system = system_factory()

        ConcreteTest.__name__ = test_class.__name__
        suite.addTests(loader.loadTestsFromTestCase(ConcreteTest))

    return suite


if __name__ == "__main__":
    print("This is a test library. Import and use create_test_suite() with your implementation.")
    print("\nExample usage:")
    print("  from behavior_tests import create_test_suite")
    print("  from modern_app import UserManagementSystem")
    print("  ")
    print("  suite = create_test_suite(UserManagementSystem)")
    print("  runner = unittest.TextTestRunner(verbosity=2)")
    print("  runner.run(suite)")
