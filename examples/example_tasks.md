# Example Tasks for Appian Assistant

This file contains example natural language tasks that can be processed by the Appian Assistant.

## Simple Interface Creation

### Example 1: Basic Form
```
Create an interface called "Customer Registration Form" that collects customer name, email, phone number, and address.
```

### Example 2: Dashboard
```
Create a KPI dashboard interface named "Sales Dashboard" showing total revenue, number of orders, average order value, and top customers.
```

### Example 3: Multi-Step Form
```
Create a multi-step onboarding interface called "Employee Onboarding" with steps for:
1. Personal information (name, email, phone)
2. Employment details (department, job title, start date)
3. System preferences (language, timezone, notifications)
4. Review and submit
```

## Modifying Existing Objects

### Example 4: Add Field to Form
```
Modify the "Customer Registration Form" interface to add a "Company Name" field after the customer name field.
```

### Example 5: Update Validation
```
Update the "Customer Registration Form" to add validation that email must be a valid format and phone number is required.
```

## Expression Rules

### Example 6: Calculation Rule
```
Create an expression rule called "CalculateOrderTotal" that takes an array of order items and calculates the total price including tax (7.5%).
```

### Example 7: Date Formatting Rule
```
Create an expression rule called "FormatBusinessDate" that takes a date and returns it formatted as "Mon, Jan 15, 2025".
```

## Constants

### Example 8: Configuration Constant
```
Create a constant called "DEFAULT_TIMEOUT_SECONDS" with a value of 30.
```

### Example 9: Status Options
```
Create a constant called "ORDER_STATUS_OPTIONS" with values: Pending, Confirmed, Shipped, Delivered, Cancelled.
```

## Complex Requirements with Acceptance Criteria

### Example 10: Full Interface with Requirements
```
Create an interface called "Case Management Dashboard" with the following requirements:

Requirements:
- Display 4 KPI cards at the top showing: Open Cases, Avg Resolution Time, Customer Satisfaction, SLA Compliance
- Below KPIs, show a filterable grid of recent cases
- Grid should show: Case ID, Title, Status, Priority, Assigned To, Created Date
- Allow filtering by Status and Priority
- Include a "Create New Case" button
- Use card layout for clean visual separation

Acceptance Criteria:
- KPIs should update in real-time
- Grid should support sorting by all columns
- Filter selections should persist
- Mobile responsive layout
- All case data should come from the Case record type
```

## Data Structure Tasks

### Example 11: Record Type Configuration
```
Create a record type called "Customer" with these fields:
- id (Number, primary key)
- firstName (Text)
- lastName (Text)
- email (Text)
- phone (Text)
- status (Text)
- createdDate (Date)
```

## Testing Tasks

Use these simple tasks to test the system:

1. `Create an interface called "Test Form" with a name field and submit button`
2. `Create an expression rule called "SayHello" that returns "Hello World"`
3. `Create a constant called "APP_VERSION" with value "1.0.0"`
4. `Create a KPI dashboard interface called "Metrics Dashboard"`
5. `Create a multi-step form interface called "User Registration"`

## Edge Cases and Complex Scenarios

### Example 12: Complex Business Logic
```
Create an expression rule called "DetermineDiscountTier" that:
- Takes customer purchase history (total spent) as input
- Returns "Gold" if spent > $10,000
- Returns "Silver" if spent > $5,000
- Returns "Bronze" if spent > $1,000
- Returns "Standard" otherwise
```

### Example 13: Interface with Dynamic Behavior
```
Create an interface called "Product Catalog" where:
- User can select a product category from a dropdown
- Based on selection, display relevant products in a grid
- Each product shows: image, name, price, description
- Include "Add to Cart" button for each product
- Show running total of cart items
```
