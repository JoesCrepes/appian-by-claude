/**
 * User Onboarding SAIL Interface
 *
 * This interface provides a comprehensive onboarding experience for new users.
 * It collects essential user information, department details, and system preferences.
 */

a!formLayout(
  label: "New User Onboarding",
  contents: {
    /* Welcome Section */
    a!sectionLayout(
      label: "Welcome!",
      contents: {
        a!richTextDisplayField(
          value: {
            a!richTextItem(
              text: "Welcome to the team! ",
              size: "MEDIUM",
              style: "STRONG"
            ),
            a!richTextItem(
              text: "Please complete the following information to set up your account.",
              size: "MEDIUM"
            )
          }
        )
      }
    ),

    /* Personal Information Section */
    a!sectionLayout(
      label: "Personal Information",
      contents: {
        a!columnsLayout(
          columns: {
            a!columnLayout(
              contents: {
                a!textField(
                  label: "First Name",
                  value: ri!firstName,
                  saveInto: ri!firstName,
                  required: true,
                  validations: {
                    if(
                      len(ri!firstName) < 2,
                      "First name must be at least 2 characters",
                      null
                    )
                  }
                )
              }
            ),
            a!columnLayout(
              contents: {
                a!textField(
                  label: "Last Name",
                  value: ri!lastName,
                  saveInto: ri!lastName,
                  required: true,
                  validations: {
                    if(
                      len(ri!lastName) < 2,
                      "Last name must be at least 2 characters",
                      null
                    )
                  }
                )
              }
            )
          }
        ),
        a!textField(
          label: "Email Address",
          value: ri!email,
          saveInto: ri!email,
          required: true,
          validations: {
            if(
              not(regexmatch("^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", ri!email)),
              "Please enter a valid email address",
              null
            )
          },
          placeholder: "user@company.com"
        ),
        a!textField(
          label: "Phone Number",
          value: ri!phoneNumber,
          saveInto: ri!phoneNumber,
          placeholder: "+1 (555) 123-4567"
        )
      }
    ),

    /* Employment Information Section */
    a!sectionLayout(
      label: "Employment Information",
      contents: {
        a!dropdownField(
          label: "Department",
          choiceLabels: {
            "Engineering",
            "Product Management",
            "Sales",
            "Marketing",
            "Human Resources",
            "Finance",
            "Customer Support",
            "Operations"
          },
          choiceValues: {
            "ENG",
            "PM",
            "SALES",
            "MARKETING",
            "HR",
            "FINANCE",
            "SUPPORT",
            "OPS"
          },
          value: ri!department,
          saveInto: ri!department,
          required: true,
          placeholder: "-- Select Department --"
        ),
        a!dropdownField(
          label: "Job Title",
          choiceLabels: {
            "Software Engineer",
            "Senior Software Engineer",
            "Engineering Manager",
            "Product Manager",
            "Sales Representative",
            "Account Executive",
            "Marketing Specialist",
            "HR Coordinator",
            "Financial Analyst",
            "Support Specialist",
            "Operations Manager"
          },
          choiceValues: {
            "SW_ENG",
            "SR_SW_ENG",
            "ENG_MGR",
            "PM",
            "SALES_REP",
            "ACCT_EXEC",
            "MKT_SPEC",
            "HR_COORD",
            "FIN_ANALYST",
            "SUP_SPEC",
            "OPS_MGR"
          },
          value: ri!jobTitle,
          saveInto: ri!jobTitle,
          required: true,
          placeholder: "-- Select Job Title --"
        ),
        a!dateField(
          label: "Start Date",
          value: ri!startDate,
          saveInto: ri!startDate,
          required: true,
          validations: {
            if(
              or(
                isnull(ri!startDate),
                ri!startDate < today()
              ),
              "Start date should be today or a future date",
              null
            )
          }
        ),
        a!dropdownField(
          label: "Manager",
          choiceLabels: ri!managerLabels,
          choiceValues: ri!managerValues,
          value: ri!manager,
          saveInto: ri!manager,
          required: true,
          placeholder: "-- Select Manager --"
        )
      }
    ),

    /* System Preferences Section */
    a!sectionLayout(
      label: "System Preferences",
      contents: {
        a!dropdownField(
          label: "Preferred Language",
          choiceLabels: {
            "English",
            "Spanish",
            "French",
            "German",
            "Chinese (Simplified)",
            "Japanese"
          },
          choiceValues: {
            "en",
            "es",
            "fr",
            "de",
            "zh",
            "ja"
          },
          value: ri!language,
          saveInto: ri!language,
          required: true,
          placeholder: "-- Select Language --"
        ),
        a!dropdownField(
          label: "Time Zone",
          choiceLabels: {
            "Eastern Time (ET)",
            "Central Time (CT)",
            "Mountain Time (MT)",
            "Pacific Time (PT)",
            "Greenwich Mean Time (GMT)",
            "Central European Time (CET)"
          },
          choiceValues: {
            "America/New_York",
            "America/Chicago",
            "America/Denver",
            "America/Los_Angeles",
            "Europe/London",
            "Europe/Paris"
          },
          value: ri!timeZone,
          saveInto: ri!timeZone,
          required: true,
          placeholder: "-- Select Time Zone --"
        ),
        a!checkboxField(
          label: "Notification Preferences",
          choiceLabels: {
            "Email notifications for task assignments",
            "Email notifications for process updates",
            "Mobile push notifications",
            "Daily digest email"
          },
          choiceValues: {
            "EMAIL_TASKS",
            "EMAIL_PROCESSES",
            "MOBILE_PUSH",
            "DAILY_DIGEST"
          },
          value: ri!notificationPreferences,
          saveInto: ri!notificationPreferences
        )
      }
    ),

    /* Access & Permissions Section */
    a!sectionLayout(
      label: "Access & Permissions",
      contents: {
        a!checkboxField(
          label: "System Access Required",
          choiceLabels: {
            "CRM System",
            "Project Management Tool",
            "Document Repository",
            "HR Portal",
            "Financial Systems",
            "Customer Support Platform"
          },
          choiceValues: {
            "CRM",
            "PM_TOOL",
            "DOC_REPO",
            "HR_PORTAL",
            "FIN_SYS",
            "SUPPORT"
          },
          value: ri!systemAccess,
          saveInto: ri!systemAccess,
          helpTooltip: "Select all systems this user needs access to"
        ),
        a!paragraphField(
          label: "Additional Access Notes",
          value: ri!accessNotes,
          saveInto: ri!accessNotes,
          placeholder: "Any special access requirements or notes...",
          height: "SHORT"
        )
      }
    ),

    /* Agreement Section */
    a!sectionLayout(
      label: "Agreements & Policies",
      contents: {
        a!checkboxField(
          label: "Required Acknowledgments",
          choiceLabels: {
            "I have read and agree to the Terms of Service",
            "I have read and agree to the Privacy Policy",
            "I acknowledge the Code of Conduct",
            "I understand the Security and Data Protection policies"
          },
          choiceValues: {
            "TERMS",
            "PRIVACY",
            "CODE_CONDUCT",
            "SECURITY"
          },
          value: ri!agreements,
          saveInto: ri!agreements,
          required: true,
          validations: {
            if(
              length(ri!agreements) < 4,
              "All acknowledgments must be accepted to proceed",
              null
            )
          }
        )
      }
    ),

    /* Progress Indicator */
    a!richTextDisplayField(
      value: {
        a!richTextItem(
          text: "Completion: ",
          style: "STRONG"
        ),
        a!richTextItem(
          text: if(
            and(
              not(isnull(ri!firstName)),
              not(isnull(ri!lastName)),
              not(isnull(ri!email)),
              not(isnull(ri!department)),
              not(isnull(ri!jobTitle)),
              not(isnull(ri!startDate)),
              not(isnull(ri!manager)),
              not(isnull(ri!language)),
              not(isnull(ri!timeZone)),
              length(ri!agreements) = 4
            ),
            "100% - Ready to Submit!",
            concat(
              text(
                round(
                  (
                    if(not(isnull(ri!firstName)), 10, 0) +
                    if(not(isnull(ri!lastName)), 10, 0) +
                    if(not(isnull(ri!email)), 10, 0) +
                    if(not(isnull(ri!department)), 15, 0) +
                    if(not(isnull(ri!jobTitle)), 15, 0) +
                    if(not(isnull(ri!startDate)), 10, 0) +
                    if(not(isnull(ri!manager)), 10, 0) +
                    if(not(isnull(ri!language)), 10, 0) +
                    if(not(isnull(ri!timeZone)), 10, 0) +
                    if(length(ri!agreements) = 4, 10, 0)
                  ),
                  0
                ),
                "#"
              ),
              "% - Please complete required fields"
            )
          ),
          color: if(
            and(
              not(isnull(ri!firstName)),
              not(isnull(ri!lastName)),
              not(isnull(ri!email)),
              not(isnull(ri!department)),
              not(isnull(ri!jobTitle)),
              not(isnull(ri!startDate)),
              not(isnull(ri!manager)),
              not(isnull(ri!language)),
              not(isnull(ri!timeZone)),
              length(ri!agreements) = 4
            ),
            "POSITIVE",
            "SECONDARY"
          )
        )
      }
    )
  },
  buttons: a!buttonLayout(
    primaryButtons: {
      a!buttonWidget(
        label: "Submit Onboarding",
        submit: true,
        style: "PRIMARY",
        validate: true
      )
    },
    secondaryButtons: {
      a!buttonWidget(
        label: "Save as Draft",
        value: true,
        saveInto: ri!saveDraft,
        submit: true,
        style: "NORMAL",
        validate: false
      ),
      a!buttonWidget(
        label: "Cancel",
        value: true,
        saveInto: ri!cancel,
        submit: true,
        style: "NORMAL",
        validate: false
      )
    }
  )
)
