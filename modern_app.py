"""
Modern Python implementation of the 1987 COBOL User Management System.
This implementation preserves exact behavioral compatibility with the original.
"""

import random
from typing import Tuple, Optional


class UserManagementSystem:
    """
    User Management System - Python implementation preserving COBOL behavior.

    Key behavioral characteristics preserved from COBOL:
    - Fixed capacity: 100 users max, 50 sessions max
    - Space-padded 20-character strings for usernames/passwords
    - Sequential search through active entries only
    - Exact error message text
    - Token generation before session capacity check
    """

    # Constants matching COBOL fixed-size arrays
    MAX_USERS = 100
    MAX_SESSIONS = 50
    STRING_LENGTH = 20  # PIC X(20) in COBOL
    TOKEN_MIN = 100000  # 6-digit token minimum
    TOKEN_MAX = 999999  # 6-digit token maximum

    def __init__(self):
        """Initialize system with empty user and session tables."""
        self.reset()

    def reset(self) -> None:
        """Reset system to initial state (matches INITIALIZE-SYSTEM in COBOL)."""
        # User table - fixed array of 100 entries
        self.user_table = [
            {
                'name': ' ' * self.STRING_LENGTH,
                'password': ' ' * self.STRING_LENGTH,
                'active': 0
            }
            for _ in range(self.MAX_USERS)
        ]

        # Session table - fixed array of 50 entries
        self.session_table = [
            {
                'token': 0,
                'user': ' ' * self.STRING_LENGTH,
                'active': 0
            }
            for _ in range(self.MAX_SESSIONS)
        ]

        # Counters
        self.user_count = 0
        self.session_count = 0

    def _normalize_string(self, s: str) -> str:
        """
        Normalize string to COBOL PIC X(20) format (space-padded to 20 chars).

        Args:
            s: Input string

        Returns:
            String padded/truncated to exactly 20 characters
        """
        if len(s) >= self.STRING_LENGTH:
            return s[:self.STRING_LENGTH]
        return s + ' ' * (self.STRING_LENGTH - len(s))

    def register_user(self, username: str, password: str) -> Tuple[bool, str]:
        """
        Register a new user (matches REGISTER-USER in COBOL).

        Args:
            username: Username (will be normalized to 20 chars)
            password: Password (will be normalized to 20 chars)

        Returns:
            Tuple of (success: bool, message: str)
        """
        # Normalize inputs to COBOL format
        ws_username = self._normalize_string(username)
        ws_password = self._normalize_string(password)

        # CHECK IF USER ALREADY EXISTS
        # COBOL: PERFORM VARYING USER-IDX FROM 1 BY 1
        #        UNTIL USER-IDX > USER-COUNT OR WS-USER-FOUND = 1
        user_found = False
        for idx in range(self.user_count):
            if self.user_table[idx]['name'] == ws_username:
                user_found = True
                break

        if user_found:
            return (False, "ERROR: USERNAME ALREADY EXISTS!")

        # Check capacity
        if self.user_count >= self.MAX_USERS:
            return (False, "ERROR: USER DATABASE FULL!")

        # Add user (COBOL uses 1-indexed, Python uses 0-indexed)
        # COBOL: ADD 1 TO USER-COUNT, SET USER-IDX TO USER-COUNT
        self.user_table[self.user_count]['name'] = ws_username
        self.user_table[self.user_count]['password'] = ws_password
        self.user_table[self.user_count]['active'] = 1
        self.user_count += 1

        return (True, "SUCCESS: USER REGISTERED!")

    def login(self, username: str, password: str) -> Tuple[bool, Optional[int], str]:
        """
        Login user and create session (matches LOGIN-USER in COBOL).

        Args:
            username: Username
            password: Password

        Returns:
            Tuple of (success: bool, token: Optional[int], message: str)
        """
        # Normalize inputs
        ws_username = self._normalize_string(username)
        ws_password = self._normalize_string(password)

        # VERIFY CREDENTIALS
        # COBOL checks: username match AND password match AND active = 1
        user_found = False
        for idx in range(self.user_count):
            if self.user_table[idx]['name'] == ws_username:
                if self.user_table[idx]['password'] == ws_password:
                    if self.user_table[idx]['active'] == 1:
                        user_found = True
                        break

        if not user_found:
            return (False, None, "ERROR: INVALID CREDENTIALS!")

        # GENERATE TOKEN (happens BEFORE checking session capacity)
        # COBOL: PERFORM GENERATE-TOKEN
        token = self._generate_token()

        # Check session table capacity
        if self.session_count >= self.MAX_SESSIONS:
            return (False, None, "ERROR: SESSION TABLE FULL!")

        # Create session
        self.session_table[self.session_count]['token'] = token
        self.session_table[self.session_count]['user'] = ws_username
        self.session_table[self.session_count]['active'] = 1
        self.session_count += 1

        return (True, token, "SUCCESS: LOGIN APPROVED")

    def change_password(self, token: int, old_password: str, new_password: str) -> Tuple[bool, str]:
        """
        Change password using session token (matches CHANGE-PASSWORD in COBOL).

        Args:
            token: Session token (6-digit integer)
            old_password: Current password
            new_password: New password

        Returns:
            Tuple of (success: bool, message: str)
        """
        # Normalize passwords
        ws_old_password = self._normalize_string(old_password)
        ws_new_password = self._normalize_string(new_password)

        # VALIDATE SESSION TOKEN
        # COBOL: Find active session with matching token
        user_found = False
        temp_user = ' ' * self.STRING_LENGTH

        for idx in range(self.session_count):
            if self.session_table[idx]['token'] == token:
                if self.session_table[idx]['active'] == 1:
                    temp_user = self.session_table[idx]['user']
                    user_found = True
                    break

        if not user_found:
            return (False, "ERROR: INVALID SESSION TOKEN!")

        # FIND USER AND VERIFY OLD PASSWORD
        # COBOL: Two-phase validation (token then password)
        for idx in range(self.user_count):
            if self.user_table[idx]['name'] == temp_user:
                if self.user_table[idx]['password'] == ws_old_password:
                    # Password matches - update it
                    self.user_table[idx]['password'] = ws_new_password
                    return (True, "SUCCESS: PASSWORD CHANGED!")
                else:
                    # Password doesn't match
                    return (False, "ERROR: OLD PASSWORD INCORRECT!")

        # Should never reach here if session/user data is consistent
        return (False, "ERROR: INVALID SESSION TOKEN!")

    def _generate_token(self) -> int:
        """
        Generate pseudo-random 6-digit session token (matches GENERATE-TOKEN in COBOL).

        COBOL formula: FUNCTION RANDOM * 900000 + 100000
        Result: Integer in range [100000, 999999]

        Returns:
            6-digit integer token
        """
        return random.randint(self.TOKEN_MIN, self.TOKEN_MAX)

    def get_user_count(self) -> int:
        """Get current number of registered users."""
        return self.user_count

    def get_session_count(self) -> int:
        """Get current number of active sessions."""
        return self.session_count


def main():
    """
    Interactive CLI matching the COBOL menu system.
    This replicates the user interface of the original mainframe application.
    """
    system = UserManagementSystem()

    print("========================================")
    print("   USER MANAGEMENT SYSTEM v1.0         ")
    print("   LEGACY MAINFRAME APPLICATION        ")
    print("========================================")

    while True:
        print()
        print("MAIN MENU:")
        print("1. REGISTER NEW USER")
        print("2. LOGIN")
        print("3. CHANGE PASSWORD")
        print("4. EXIT")

        try:
            choice = input("ENTER CHOICE (1-4): ").strip()

            if choice == "1":
                print("--- USER REGISTRATION ---")
                username = input("ENTER USERNAME: ")
                password = input("ENTER PASSWORD: ")
                success, msg = system.register_user(username, password)
                print(msg)

            elif choice == "2":
                print("--- USER LOGIN ---")
                username = input("ENTER USERNAME: ")
                password = input("ENTER PASSWORD: ")
                success, token, msg = system.login(username, password)
                print(msg)
                if success and token:
                    print(f"YOUR SESSION TOKEN: {token}")

            elif choice == "3":
                print("--- CHANGE PASSWORD ---")
                token_str = input("ENTER SESSION TOKEN: ")
                try:
                    token = int(token_str)
                except ValueError:
                    print("ERROR: INVALID SESSION TOKEN!")
                    continue

                old_password = input("ENTER OLD PASSWORD: ")
                new_password = input("ENTER NEW PASSWORD: ")
                success, msg = system.change_password(token, old_password, new_password)
                print(msg)

            elif choice == "4":
                print("SYSTEM SHUTDOWN...")
                break

            else:
                print("INVALID CHOICE. TRY AGAIN.")

        except (KeyboardInterrupt, EOFError):
            print("\nSYSTEM SHUTDOWN...")
            break


if __name__ == "__main__":
    main()
