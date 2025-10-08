# Behavioral Specification: User Management System

## Overview
This document defines the exact behavior that MUST be preserved when migrating the COBOL User Management System to Python.

## Core Data Structures

### User Database
- Fixed-size array with maximum 100 users
- Each user entry contains:
  - `USER-NAME`: String (20 characters, space-padded)
  - `USER-PASSWORD`: String (20 characters, space-padded)
  - `USER-ACTIVE`: Integer (0 = inactive, 1 = active)
- Counter: `USER-COUNT` tracks total registered users

### Session Database
- Fixed-size array with maximum 50 sessions
- Each session entry contains:
  - `SESSION-TOKEN`: 6-digit integer (100000-999999)
  - `SESSION-USER`: String (20 characters, username)
  - `SESSION-ACTIVE`: Integer (0 = inactive, 1 = active)
- Counter: `SESSION-COUNT` tracks total active sessions

## Operations

### 1. System Initialization
**Behavior:**
- Set `USER-COUNT` to 0
- Set `SESSION-COUNT` to 0
- Initialize all user entries (1-100) with:
  - Empty username (spaces)
  - Empty password (spaces)
  - Active flag = 0
- Initialize all session entries (1-50) with:
  - Token = 0
  - Empty username (spaces)
  - Active flag = 0

### 2. User Registration
**Input:**
- Username (string)
- Password (string)

**Success Conditions:**
- Username does not already exist
- `USER-COUNT` < 100

**Behavior on Success:**
- Increment `USER-COUNT`
- Store username at position `USER-COUNT`
- Store password at position `USER-COUNT`
- Set `USER-ACTIVE` to 1
- Display: "SUCCESS: USER REGISTERED!"

**Failure Cases:**
1. **Duplicate Username:**
   - Check: Username already exists in active users (positions 1 to `USER-COUNT`)
   - Display: "ERROR: USERNAME ALREADY EXISTS!"

2. **Database Full:**
   - Check: `USER-COUNT` >= 100
   - Display: "ERROR: USER DATABASE FULL!"

**Critical Behavior:**
- Only check positions 1 through `USER-COUNT` for duplicates (not all 100 slots)
- Username comparison is exact match (case-sensitive, space-sensitive)

### 3. User Login
**Input:**
- Username (string)
- Password (string)

**Success Conditions:**
- Username exists in positions 1 to `USER-COUNT`
- Password matches stored password
- User's `USER-ACTIVE` flag = 1
- `SESSION-COUNT` < 50

**Behavior on Success:**
- Generate random 6-digit token (100000-999999)
- Increment `SESSION-COUNT`
- Store token at position `SESSION-COUNT`
- Store username at position `SESSION-COUNT`
- Set `SESSION-ACTIVE` to 1
- Display: "SUCCESS: LOGIN APPROVED"
- Display: "YOUR SESSION TOKEN: [token]"

**Failure Cases:**
1. **Invalid Credentials:**
   - Username not found, OR
   - Password doesn't match, OR
   - User inactive (`USER-ACTIVE` = 0)
   - Display: "ERROR: INVALID CREDENTIALS!"

2. **Session Table Full:**
   - Valid credentials but `SESSION-COUNT` >= 50
   - Display: "ERROR: SESSION TABLE FULL!"

**Critical Behavior:**
- Authentication requires ALL three conditions: username exists, password matches, user is active
- Token generation happens BEFORE checking session table capacity
- Login fails silently if any credential check fails (no indication which part failed)

### 4. Change Password
**Input:**
- Session token (6-digit integer)
- Old password (string)
- New password (string)

**Success Conditions:**
- Session token exists in positions 1 to `SESSION-COUNT`
- Session is active (`SESSION-ACTIVE` = 1)
- Old password matches current password for the user

**Behavior on Success:**
- Replace user's password with new password
- Display: "SUCCESS: PASSWORD CHANGED!"

**Failure Cases:**
1. **Invalid Session Token:**
   - Token not found in active sessions (positions 1 to `SESSION-COUNT`)
   - Display: "ERROR: INVALID SESSION TOKEN!"

2. **Incorrect Old Password:**
   - Valid token, but old password doesn't match
   - Display: "ERROR: OLD PASSWORD INCORRECT!"

**Critical Behavior:**
- First validate session token, then validate old password (two-step process)
- Session token must be active (`SESSION-ACTIVE` = 1)
- Password change happens in-place for the user record

## Edge Cases and Boundaries

### Capacity Limits
1. **Exactly 100 Users:**
   - User 100 can be registered
   - User 101 fails with "USER DATABASE FULL"

2. **Exactly 50 Sessions:**
   - Session 50 can be created
   - Session 51 fails with "SESSION TABLE FULL"

### String Handling
- Usernames and passwords are stored with COBOL's `PIC X(20)` format (space-padded to 20 chars)
- Comparisons are exact (spaces matter)
- Empty/uninitialized values are all spaces

### Token Generation
- Tokens are pseudo-random 6-digit integers
- Range: 100000 to 999999
- Formula: `RANDOM * 900000 + 100000`
- Not cryptographically secure
- Potential for duplicate tokens (not checked)

### Sequential Search Behavior
1. **Registration Duplicate Check:**
   - Searches positions 1 to `USER-COUNT`
   - Stops at first match

2. **Login Authentication:**
   - Searches positions 1 to `USER-COUNT`
   - Requires exact match on username, password, and active flag

3. **Session Validation:**
   - Searches positions 1 to `SESSION-COUNT`
   - Stops at first matching active token

### Multiple Sessions
- Same user can have multiple concurrent sessions
- Each login creates a new session entry
- Sessions are never explicitly invalidated (no logout)
- Session tokens can theoretically collide (not prevented)

## Error Messages (Exact Text)
All error and success messages must match exactly:

**Registration:**
- `"SUCCESS: USER REGISTERED!"`
- `"ERROR: USERNAME ALREADY EXISTS!"`
- `"ERROR: USER DATABASE FULL!"`

**Login:**
- `"SUCCESS: LOGIN APPROVED"`
- `"YOUR SESSION TOKEN: [6-digit-number]"`
- `"ERROR: INVALID CREDENTIALS!"`
- `"ERROR: SESSION TABLE FULL!"`

**Change Password:**
- `"SUCCESS: PASSWORD CHANGED!"`
- `"ERROR: INVALID SESSION TOKEN!"`
- `"ERROR: OLD PASSWORD INCORRECT!"`

## Non-Functional Requirements

### Data Persistence
- Data only exists in memory (no file/database persistence)
- Program restart loses all users and sessions

### Concurrency
- Single-threaded, sequential processing
- No concurrent access considerations

### Security
- Passwords stored in plaintext
- Tokens are predictable pseudo-random numbers
- No session expiration
- No rate limiting or brute force protection

## What MUST Be Preserved
1. ✅ Exact capacity limits (100 users, 50 sessions)
2. ✅ Exact error message text
3. ✅ Sequential search through valid entries only (1 to COUNT)
4. ✅ Two-phase validation (session token → password check)
5. ✅ Token generation before session capacity check
6. ✅ Exact authentication logic (username AND password AND active)
7. ✅ Space-padded string storage (20 characters)
8. ✅ In-memory only (no persistence)
9. ✅ Token range: 100000-999999
10. ✅ Multiple sessions per user allowed

## What Can Be Modernized
- Implementation language (Python instead of COBOL)
- Internal data structures (lists/dicts instead of fixed arrays)
- Code organization and style
- Variable naming conventions
- Comments and documentation

But behavioral output MUST remain identical.
