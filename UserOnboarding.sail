/**
 * User Onboarding SAIL Interface
 *
 * This interface provides a comprehensive onboarding experience for new users.
 * It collects essential user information, department details, and system preferences.
 *
 * Rule Inputs:
 *   - ri!userData (Map): Contains all user onboarding data with keys for each field
 *   - ri!managerOptions (Map): Contains managerLabels and managerValues arrays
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
                  value: ri!userData.firstName,
                  saveInto: a!save(ri!userData.firstName, save!value),
                  required: true,
                  validations: {
                    if(
                      len(ri!userData.firstName) < 2,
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
                  value: ri!userData.lastName,
                  saveInto: a!save(ri!userData.lastName, save!value),
                  required: true,
                  validations: {
                    if(
                      len(ri!userData.lastName) < 2,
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
          value: ri!userData.email,
          saveInto: a!save(ri!userData.email, save!value),
          required: true,
          validations: {
            if(
              not(regexmatch("^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", ri!userData.email)),
              "Please enter a valid email address",
              null
            )
          },
          placeholder: "user@company.com"
        ),
        a!textField(
          label: "Phone Number",
          value: ri!userData.phoneNumber,
          saveInto: a!save(ri!userData.phoneNumber, save!value),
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
          value: ri!userData.department,
          saveInto: a!save(ri!userData.department, save!value),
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
          value: ri!userData.jobTitle,
          saveInto: a!save(ri!userData.jobTitle, save!value),
          required: true,
          placeholder: "-- Select Job Title --"
        ),
        a!dateField(
          label: "Start Date",
          value: ri!userData.startDate,
          saveInto: a!save(ri!userData.startDate, save!value),
          required: true,
          validations: {
            if(
              or(
                isnull(ri!userData.startDate),
                ri!userData.startDate < today()
              ),
              "Start date should be today or a future date",
              null
            )
          }
        ),
        a!dropdownField(
          label: "Manager",
          choiceLabels: ri!managerOptions.labels,
          choiceValues: ri!managerOptions.values,
          value: ri!userData.manager,
          saveInto: a!save(ri!userData.manager, save!value),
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
          value: ri!userData.language,
          saveInto: a!save(ri!userData.language, save!value),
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
          value: ri!userData.timeZone,
          saveInto: a!save(ri!userData.timeZone, save!value),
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
          value: ri!userData.notificationPreferences,
          saveInto: a!save(ri!userData.notificationPreferences, save!value)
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
          value: ri!userData.systemAccess,
          saveInto: a!save(ri!userData.systemAccess, save!value),
          helpTooltip: "Select all systems this user needs access to"
        ),
        a!paragraphField(
          label: "Additional Access Notes",
          value: ri!userData.accessNotes,
          saveInto: a!save(ri!userData.accessNotes, save!value),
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
          value: ri!userData.agreements,
          saveInto: a!save(ri!userData.agreements, save!value),
          required: true,
          validations: {
            if(
              length(ri!userData.agreements) < 4,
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
              not(isnull(ri!userData.firstName)),
              not(isnull(ri!userData.lastName)),
              not(isnull(ri!userData.email)),
              not(isnull(ri!userData.department)),
              not(isnull(ri!userData.jobTitle)),
              not(isnull(ri!userData.startDate)),
              not(isnull(ri!userData.manager)),
              not(isnull(ri!userData.language)),
              not(isnull(ri!userData.timeZone)),
              length(ri!userData.agreements) = 4
            ),
            "100% - Ready to Submit!",
            concat(
              text(
                round(
                  (
                    if(not(isnull(ri!userData.firstName)), 10, 0) +
                    if(not(isnull(ri!userData.lastName)), 10, 0) +
                    if(not(isnull(ri!userData.email)), 10, 0) +
                    if(not(isnull(ri!userData.department)), 15, 0) +
                    if(not(isnull(ri!userData.jobTitle)), 15, 0) +
                    if(not(isnull(ri!userData.startDate)), 10, 0) +
                    if(not(isnull(ri!userData.manager)), 10, 0) +
                    if(not(isnull(ri!userData.language)), 10, 0) +
                    if(not(isnull(ri!userData.timeZone)), 10, 0) +
                    if(length(ri!userData.agreements) = 4, 10, 0)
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
              not(isnull(ri!userData.firstName)),
              not(isnull(ri!userData.lastName)),
              not(isnull(ri!userData.email)),
              not(isnull(ri!userData.department)),
              not(isnull(ri!userData.jobTitle)),
              not(isnull(ri!userData.startDate)),
              not(isnull(ri!userData.manager)),
              not(isnull(ri!userData.language)),
              not(isnull(ri!userData.timeZone)),
              length(ri!userData.agreements) = 4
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
        saveInto: a!save(ri!userData.saveDraft, save!value),
        submit: true,
        style: "NORMAL",
        validate: false
      ),
      a!buttonWidget(
        label: "Cancel",
        value: true,
        saveInto: a!save(ri!userData.cancel, save!value),
        submit: true,
        style: "NORMAL",
        validate: false
      )
    }
  )
)
