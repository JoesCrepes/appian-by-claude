# User Onboarding SAIL Interface

This repository contains a comprehensive SAIL interface for onboarding new users in Appian.

## Overview

The `UserOnboarding.sail` interface provides a complete onboarding experience that collects essential user information, employment details, system preferences, and required policy acknowledgments.

## Features

### 1. Personal Information
- First and last name with validation
- Email address with format validation
- Phone number (optional)

### 2. Employment Information
- Department selection (8 departments)
- Job title selection (11 common job titles)
- Start date with validation (future dates only)
- Manager assignment

### 3. System Preferences
- Language selection (6 languages supported)
- Time zone configuration (6 major time zones)
- Notification preferences (email, mobile, digest options)

### 4. Access & Permissions
- System access selection (6 common systems)
- Additional access notes field

### 5. Agreements & Policies
- Terms of Service acceptance
- Privacy Policy acceptance
- Code of Conduct acknowledgment
- Security and Data Protection acknowledgment

### 6. Progress Tracking
- Real-time completion percentage display
- Visual feedback on form completion status

## Rule Inputs Required

This interface uses a simplified map-based structure with only 2 rule inputs:

### Primary Rule Inputs

| Rule Input | Type | Required | Description |
|------------|------|----------|-------------|
| `ri!userData` | Map | Yes | Contains all user onboarding data as key-value pairs |
| `ri!managerOptions` | Map | Yes | Contains manager dropdown options (labels and values arrays) |

### userData Map Keys

The `ri!userData` map should contain the following keys:

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `firstName` | Text | Yes | User's first name |
| `lastName` | Text | Yes | User's last name |
| `email` | Text | Yes | User's email address |
| `phoneNumber` | Text | No | User's phone number |
| `department` | Text | Yes | Selected department code |
| `jobTitle` | Text | Yes | Selected job title code |
| `startDate` | Date | Yes | Employment start date |
| `manager` | Integer/Text | Yes | Selected manager ID |
| `language` | Text | Yes | Preferred language code |
| `timeZone` | Text | Yes | Selected time zone |
| `notificationPreferences` | Text Array | No | Selected notification types |
| `systemAccess` | Text Array | No | Selected systems for access |
| `accessNotes` | Text | No | Additional access notes |
| `agreements` | Text Array | Yes | Accepted agreements (must be all 4) |
| `saveDraft` | Boolean | No | Flag for save as draft action |
| `cancel` | Boolean | No | Flag for cancel action |

### managerOptions Map Keys

The `ri!managerOptions` map should contain:

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `labels` | Text Array | Yes | List of manager names for dropdown display |
| `values` | Any Type Array | Yes | List of manager IDs corresponding to labels |

### Example Initialization

```
ri!userData: a!map(
  firstName: null,
  lastName: null,
  email: null,
  phoneNumber: null,
  department: null,
  jobTitle: null,
  startDate: null,
  manager: null,
  language: null,
  timeZone: null,
  notificationPreferences: {},
  systemAccess: {},
  accessNotes: null,
  agreements: {},
  saveDraft: false,
  cancel: false
)

ri!managerOptions: a!map(
  labels: {"John Smith", "Jane Doe", "Bob Johnson"},
  values: {1, 2, 3}
)
```

## Validation Rules

The interface includes several validation rules:

1. **First/Last Name**: Minimum 2 characters
2. **Email**: Valid email format (regex validation)
3. **Start Date**: Must be today or future date
4. **Agreements**: All 4 agreements must be accepted

## Button Actions

- **Submit Onboarding**: Primary action, validates all required fields
- **Save as Draft**: Saves progress without validation
- **Cancel**: Cancels the onboarding process

## Integration

To integrate this interface into your Appian application:

1. Import the `UserOnboarding.sail` file into your Appian environment
2. Create a corresponding process model to handle the submitted data
3. Initialize the process variables:
   - `pv!userData` as Map (Any Type)
   - `pv!managerOptions` as Map (Any Type)
4. Populate `pv!managerOptions` from your user directory:
   ```
   pv!managerOptions: a!map(
     labels: /* Query manager names */,
     values: /* Query manager IDs */
   )
   ```
5. Pass the map variables to the interface as rule inputs
6. After form submission, access all user data through `pv!userData`:
   - `pv!userData.firstName`
   - `pv!userData.email`
   - `pv!userData.department`
   - etc.
7. Set up database tables or CDTs to store the onboarding information
8. Create follow-up processes for:
   - Account creation
   - System access provisioning
   - Manager notifications
   - Welcome email sending

### Benefits of Map-Based Approach

- **Simplified interface definition**: Only 2 rule inputs instead of 18+
- **Easier data passing**: Pass entire userData map to process models and integrations
- **Better maintainability**: Add new fields without changing interface signature
- **Cleaner code**: All related data grouped in a single structure
- **Flexible integration**: Easy to serialize and deserialize for external systems

## Customization

The interface can be easily customized:

- **Add/Remove Departments**: Modify the choiceLabels and choiceValues in the Department dropdown
- **Add/Remove Job Titles**: Modify the choiceLabels and choiceValues in the Job Title dropdown
- **Additional Fields**: Add new sections or fields as needed
- **Styling**: Adjust colors, spacing, and layout using SAIL components
- **Localization**: Add support for additional languages

## Best Practices

1. **Data Privacy**: Ensure all personal information is handled according to your privacy policies
2. **Access Control**: Restrict who can view and submit onboarding forms
3. **Audit Trail**: Log all onboarding submissions for compliance
4. **Testing**: Thoroughly test all validations and data flows
5. **Mobile Optimization**: Test the interface on mobile devices

## License

This interface is provided as-is for use in Appian applications.
