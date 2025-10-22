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

To use this interface, configure the following Rule Inputs (ri!):

| Rule Input | Type | Required | Description |
|------------|------|----------|-------------|
| `ri!firstName` | Text | Yes | User's first name |
| `ri!lastName` | Text | Yes | User's last name |
| `ri!email` | Text | Yes | User's email address |
| `ri!phoneNumber` | Text | No | User's phone number |
| `ri!department` | Text | Yes | Selected department code |
| `ri!jobTitle` | Text | Yes | Selected job title code |
| `ri!startDate` | Date | Yes | Employment start date |
| `ri!manager` | Integer/Text | Yes | Selected manager ID |
| `ri!managerLabels` | Text Array | Yes | List of manager names for dropdown |
| `ri!managerValues` | Any Type Array | Yes | List of manager IDs for dropdown |
| `ri!language` | Text | Yes | Preferred language code |
| `ri!timeZone` | Text | Yes | Selected time zone |
| `ri!notificationPreferences` | Text Array | No | Selected notification types |
| `ri!systemAccess` | Text Array | No | Selected systems for access |
| `ri!accessNotes` | Text | No | Additional access notes |
| `ri!agreements` | Text Array | Yes | Accepted agreements (must be all 4) |
| `ri!saveDraft` | Boolean | No | Flag for save as draft action |
| `ri!cancel` | Boolean | No | Flag for cancel action |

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
3. Configure the `ri!managerLabels` and `ri!managerValues` from your user directory
4. Set up database tables or CDTs to store the onboarding information
5. Create follow-up processes for:
   - Account creation
   - System access provisioning
   - Manager notifications
   - Welcome email sending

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
