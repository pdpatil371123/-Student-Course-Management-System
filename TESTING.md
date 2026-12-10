# Testing Documentation

## Student and Course Management System

### 1. Introduction

This document describes the testing performed on the Student and Course Management System API. The application was tested using PowerShell and Flask.

### 2. Testing Environment

- Backend: Python Flask
- Database: MySQL
- API Testing Tool: PowerShell
- Authentication: JWT
- Local Server: http://127.0.0.1:5000

### 3. Test Cases and Results

| No.| Test Case                         Expected Result                            Status |

| 1  | Database connection               Database connects successfully             Passed |
| 2  | Retrieve all courses              Displays all available courses             Passed |
| 3  | Retrieve all students             Displays students with course detils       Passed |
| 4  | Search student                    Returns matching student details           Passed |
| 5  | Student views own profile         Displays own profile                       Passed |
| 6  | Student accesses admin-only API   Returns 403 Forbidden                      Passed |
| 7  | Filter students by course         Displays students in selected course       Passed |
| 8  | Retrieve students by course       Displays students enrolled in the course   Passed |
| 9  | Admin views student details       Displays complete student information      Passed |
| 10 | Update student details            Updates student information successfully   Passed |
| 11 | Add student                       Creates student successfully               Passed |
| 12 | Delete student                    Deletes student successfully               Passed |
| 13 | Add course                        Creates course successfully                Passed |
| 14 | Update course                     Updates course successfully                Passed |
| 15 | Delete course                     Deletes course successfully                Passed |

### 4. Additional Verification

- Verified that deleted temporary student records are no longer accessible.
- Verified that deleted temporary courses are no longer available.
- Confirmed that the original five courses remain in the database.
- Restored the original student details after update testing.

### 5. Conclusion

The Student and Course Management System API was tested successfully. Student management, course management, authentication, authorization, search, filtering, and database operations worked as expected.