# CV Maker Assistant – Test Cases

This document records the test scenarios for the CV Maker Assistant.

## 1. Input Validation

| ID | Test Scenario | Test Input | Expected Result | Status |
|---|---|---|---|---|
| TC-001 | Valid employment duration | `2022-2025` | Accept input | Pass |
| TC-002 | Current employment | `2025-Present` | Accept input | Pass |
| TC-003 | Current employment alternative | `2024-Current` | Accept input | Pass |
| TC-004 | Duration in years | `2 years` | Accept input | Pass |
| TC-005 | Multiple durations | `6 months, 2 years` | Accept input | Pass |
| TC-006 | Future employment end year | `2025-2028` | Accept input | Pass |
| TC-007 | Starting year after ending year | `2025-2022` | Reject input | Pass |
| TC-008 | Empty entry in duration list | `2 years,,6 months` | Reject input | Pass |
| TC-009 | Invalid duration text | `abc` | Reject input | Pass |
| TC-010 | Empty duration | Empty input | Reject input | Pass |
| TC-011 | Expected future graduation year | `2027`, `2028`, `2031` | Accept future years within five years | Pass |ars | Pending |
| TC-012 | Empty name | Empty input | Display validation error | Pass |
| TC-013 | Invalid email | Invalid email format | Reject input | To verify |
| TC-014 | Valid email | Valid email format | Accept input | To verify |

## 2. CAPTCHA Verification

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| TC-015 | Open application before CAPTCHA verification | Chatbot remains inaccessible | Pass |
| TC-016 | Enter an incorrect CAPTCHA answer | Verification is rejected | Pass |
| TC-017 | Enter the correct CAPTCHA answer | Application becomes accessible | Pass |

## 3. Chatbot Functionality

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| TC-018 | Start CV creation | Chatbot begins collecting CV information | Pass |
| TC-019 | Enter an unrelated prompt | Prompt is rejected before an AI request | To verify |
| TC-020 | Enter valid CV information | Chatbot proceeds to the next question | Pass |
| TC-021 | Enter multiple work experiences | All experiences are collected correctly | Pass |
| TC-022 | Provide mismatched experience information | Validation prevents incorrect experience grouping | To verify |

## 4. AI Features

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| TC-023 | Run AI CV review | AI provides CV feedback | Pass |
| TC-024 | Request AI content improvements | AI suggests improved CV content | Pass |
| TC-025 | Approve an AI suggestion | Updated content is reflected in the CV | Pass |
| TC-026 | AI service/API failure | Application handles the error gracefully | To verify |

## 5. Templates and PDF Generation

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| TC-027 | Select Professional template | Professional template is applied | Pass |
| TC-028 | Select Modern template | Modern template is applied | Pass |
| TC-029 | Select Minimal template | Minimal template is applied | Pass |
| TC-030 | Generate CV PDF | PDF is generated successfully | Pass |
| TC-031 | Download generated PDF | User can download the PDF | Pass |
| TC-032 | Generate CV with multiple experiences | All experience entries appear correctly in the PDF | Pass |

## 6. Navigation and Session Handling

| ID | Test Scenario | Expected Result | Status |
|---|---|---|---|
| TC-033 | Open application after CAPTCHA | CV Builder section is accessible | Pass |
| TC-034 | Open AI Review before CV completion | AI Review remains disabled | To verify |
| TC-035 | Open Templates before CV completion | Templates remain disabled | To verify |
| TC-036 | Open Export before CV completion | Export remains disabled | To verify |
| TC-037 | Complete CV information | All navigation sections become accessible | Pass |
| TC-038 | Restart the application workflow | CV creation starts again | To verify |

## Status Legend

- **Pass:** Test has been reported as successfully tested.
- **Fail:** Test was executed and did not produce the expected result.
- **Pending:** A known issue remains unresolved.
- **To verify:** Test scenario is documented but still needs confirmation.
