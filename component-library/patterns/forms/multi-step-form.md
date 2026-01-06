# Multi-Step Form Pattern

## Overview
A form pattern that breaks long forms into multiple logical steps, improving user experience and reducing cognitive load. Ideal for complex data collection processes like onboarding, applications, or configuration wizards.

## Design Constraints
- Maximum 5-7 steps for optimal user experience
- Each step should take 2-5 minutes to complete
- Progress indicator must be visible on all steps
- Navigation between steps must preserve data
- Final step should include review/confirmation
- Validation can be per-step or final submission

## SAIL Structure
```
a!formLayout
├── contents
│   ├── richTextDisplayField (progress indicator)
│   ├── sectionLayout (current step content)
│   │   └── [step-specific fields]
│   └── richTextDisplayField (optional: step instructions)
└── buttons
    ├── primaryButtons (Next/Submit)
    └── secondaryButtons (Previous/Save Draft)
```

## Configuration Options
- **Number of steps**: 2-7 steps
- **Progress display**: stepped indicator, progress bar, or percentage
- **Validation timing**: per-step or on final submit
- **Save draft**: optional ability to save progress
- **Step navigation**: allow jumping to previous steps or sequential only

## Usage Guidelines

### When to use:
- Forms with 10+ fields that can be logically grouped
- Complex processes requiring user guidance
- Data collection spanning multiple domains
- Processes where users may need to pause and return

### When NOT to use:
- Simple forms with <10 fields (use single-page form)
- Processes requiring simultaneous view of all fields
- Quick data entry tasks
- Read-only review interfaces

## Visual Layout

```
Step 1 of 4: Personal Information
●━━━○━━━○━━━○

[Form fields for current step]

[Previous]  [Save Draft]  [Next →]
```

## Sample SAIL Code

```sail
a!localVariables(
  local!currentStep: 1,
  local!totalSteps: 4,
  local!formData: a!map(
    /* Step 1: Personal Info */
    firstName: null,
    lastName: null,
    email: null,
    /* Step 2: Employment */
    department: null,
    jobTitle: null,
    startDate: null,
    /* Step 3: Preferences */
    language: null,
    timezone: null,
    /* Step 4: Review */
  ),

  a!formLayout(
    label: "New User Onboarding",
    contents: {
      /* Progress Indicator */
      a!richTextDisplayField(
        value: {
          a!richTextItem(
            text: "Step " & local!currentStep & " of " & local!totalSteps & ": ",
            style: "STRONG"
          ),
          a!richTextItem(
            text: choose(
              local!currentStep,
              "Personal Information",
              "Employment Details",
              "System Preferences",
              "Review & Submit"
            )
          )
        }
      ),

      /* Progress Bar */
      a!progressBarField(
        fill: local!currentStep / local!totalSteps,
        showPercentage: false
      ),

      /* Step 1: Personal Information */
      if(
        local!currentStep = 1,
        a!sectionLayout(
          label: "Personal Information",
          contents: {
            a!textField(
              label: "First Name",
              value: local!formData.firstName,
              saveInto: local!formData.firstName,
              required: true
            ),
            a!textField(
              label: "Last Name",
              value: local!formData.lastName,
              saveInto: local!formData.lastName,
              required: true
            ),
            a!textField(
              label: "Email Address",
              value: local!formData.email,
              saveInto: local!formData.email,
              required: true
            )
          }
        ),
        {}
      ),

      /* Step 2: Employment Details */
      if(
        local!currentStep = 2,
        a!sectionLayout(
          label: "Employment Details",
          contents: {
            a!dropdownField(
              label: "Department",
              choiceLabels: {"Engineering", "Sales", "Marketing", "HR"},
              choiceValues: {"ENG", "SALES", "MKT", "HR"},
              value: local!formData.department,
              saveInto: local!formData.department,
              required: true
            ),
            a!textField(
              label: "Job Title",
              value: local!formData.jobTitle,
              saveInto: local!formData.jobTitle,
              required: true
            ),
            a!dateField(
              label: "Start Date",
              value: local!formData.startDate,
              saveInto: local!formData.startDate,
              required: true
            )
          }
        ),
        {}
      ),

      /* Step 3: System Preferences */
      if(
        local!currentStep = 3,
        a!sectionLayout(
          label: "System Preferences",
          contents: {
            a!dropdownField(
              label: "Preferred Language",
              choiceLabels: {"English", "Spanish", "French"},
              choiceValues: {"en", "es", "fr"},
              value: local!formData.language,
              saveInto: local!formData.language,
              required: true
            ),
            a!dropdownField(
              label: "Time Zone",
              choiceLabels: {"Eastern", "Central", "Mountain", "Pacific"},
              choiceValues: {"ET", "CT", "MT", "PT"},
              value: local!formData.timezone,
              saveInto: local!formData.timezone,
              required: true
            )
          }
        ),
        {}
      ),

      /* Step 4: Review & Confirm */
      if(
        local!currentStep = 4,
        a!sectionLayout(
          label: "Review Your Information",
          contents: {
            a!richTextDisplayField(
              label: "Personal Information",
              value: {
                "Name: " & local!formData.firstName & " " & local!formData.lastName,
                char(10),
                "Email: " & local!formData.email
              }
            ),
            a!richTextDisplayField(
              label: "Employment",
              value: {
                "Department: " & local!formData.department,
                char(10),
                "Job Title: " & local!formData.jobTitle,
                char(10),
                "Start Date: " & text(local!formData.startDate, "MMM dd, yyyy")
              }
            ),
            a!richTextDisplayField(
              label: "Preferences",
              value: {
                "Language: " & local!formData.language,
                char(10),
                "Time Zone: " & local!formData.timezone
              }
            )
          }
        ),
        {}
      )
    },
    buttons: a!buttonLayout(
      primaryButtons: {
        a!buttonWidget(
          label: if(local!currentStep < local!totalSteps, "Next", "Submit"),
          icon: if(local!currentStep < local!totalSteps, "arrow-right", "check"),
          style: "PRIMARY",
          saveInto: {
            a!save(
              local!currentStep,
              if(
                local!currentStep < local!totalSteps,
                local!currentStep + 1,
                local!currentStep
              )
            )
          },
          submit: local!currentStep = local!totalSteps
        )
      },
      secondaryButtons: {
        a!buttonWidget(
          label: "Previous",
          icon: "arrow-left",
          style: "NORMAL",
          saveInto: a!save(local!currentStep, local!currentStep - 1),
          showWhen: local!currentStep > 1
        ),
        a!buttonWidget(
          label: "Save Draft",
          style: "NORMAL",
          saveInto: {
            /* Save draft logic */
          }
        )
      }
    )
  )
)
```

## Related Patterns
- **Single Page Form** - Simpler alternative for shorter forms
- **Inline Edit Form** - For editing existing records
- **Modal Workflow** - For multi-step processes in overlays

## Best Practices
1. **Logical Grouping**: Group related fields together in each step
2. **Clear Progress**: Always show current step and total steps
3. **Data Persistence**: Save data when navigating between steps
4. **Validation Strategy**:
   - Light validation during steps (required fields)
   - Comprehensive validation on final submit
5. **Step Naming**: Use clear, descriptive names for each step
6. **Review Step**: Always include a final review before submission
7. **Save Draft**: Consider allowing users to save progress
8. **Navigation**: Allow backward navigation, be cautious with forward skipping
9. **Mobile**: Test on mobile devices - consider fewer fields per step
10. **Completion Time**: Estimate 2-5 minutes per step

## Validation Approach

### Per-Step Validation (Recommended)
- Validate required fields before allowing "Next"
- Show validation errors immediately
- Prevents incomplete data in later steps

### Final Validation Only
- Faster navigation between steps
- Validate all fields on final submit
- May require user to navigate back to fix errors

## Error Handling
- Show which step contains errors
- Allow direct navigation to error step
- Highlight fields with errors
- Provide clear error messages

## Accessibility Considerations
- Announce step changes to screen readers
- Ensure keyboard navigation works correctly
- Provide clear focus management
- Use ARIA labels for progress indicator
