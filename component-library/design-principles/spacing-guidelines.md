# Spacing Guidelines

## Overview
Consistent spacing creates visual hierarchy, improves readability, and provides a professional appearance. Appian provides standard spacing options that should be used consistently across interfaces.

## Appian Spacing Options

### Margin Below
Controls vertical spacing between components:
- `NONE` - No spacing (0px)
- `EVEN_LESS` - Minimal spacing (4px)
- `LESS` - Reduced spacing (8px)
- `STANDARD` - Default spacing (16px) **[Recommended default]**
- `MORE` - Increased spacing (24px)
- `EVEN_MORE` - Maximum spacing (32px)

### When to Use Each

#### NONE
- Between tightly related components
- Inside cardLayout contents
- Grid/table rows (spacing handled by component)

#### EVEN_LESS / LESS
- Between label and related content
- Between form field and helper text
- Inside dense UI sections

#### STANDARD (Default)
- **Use as the default for most components**
- Between form fields
- Between section layouts
- Between cards

#### MORE
- After major sections
- Before important call-to-action buttons
- To emphasize separation

#### EVEN_MORE
- Between distinct functional areas
- After hero sections
- Before footer sections

## Spacing Patterns

### Form Fields
```sail
a!textField(
  label: "Field Label",
  value: local!value,
  saveInto: local!value,
  marginBelow: "STANDARD"  /* Standard spacing between fields */
)
```

### Section Layouts
```sail
a!sectionLayout(
  label: "Section Title",
  contents: {
    /* contents */
  },
  marginBelow: "MORE"  /* More spacing after sections */
)
```

### Card Layouts
```sail
a!cardLayout(
  contents: {
    /* contents use LESS or NONE inside card */
  },
  height: "AUTO",
  marginBelow: "STANDARD"  /* Standard spacing between cards */
)
```

### Button Layouts
```sail
a!buttonLayout(
  primaryButtons: {
    a!buttonWidget(
      label: "Submit",
      submit: true
    )
  },
  marginAbove: "MORE"  /* More spacing before buttons */
)
```

## Column Spacing

Appian automatically handles column spacing in `a!columnsLayout`. Follow these guidelines:

### Column Widths
- Use `"AUTO"` for equal-width columns
- Use `"NARROW"`, `"MEDIUM"`, `"WIDE"` for specific widths
- Use combinations for balanced layouts

### Example
```sail
a!columnsLayout(
  columns: {
    a!columnLayout(
      contents: {/* ... */},
      width: "WIDE"
    ),
    a!columnLayout(
      contents: {/* ... */},
      width: "NARROW"
    )
  }
)
```

## Common Spacing Patterns

### Dashboard Cards
```sail
/* Equal spacing between KPI cards */
a!cardLayout(
  contents: {...},
  marginBelow: "STANDARD"
)
```

### Form Sections
```sail
a!sectionLayout(
  label: "Personal Information",
  contents: {...},
  marginBelow: "MORE"  /* More space between sections */
),
a!sectionLayout(
  label: "Address Information",
  contents: {...},
  marginBelow: "MORE"
)
```

### Related Fields
```sail
/* Group related fields with less spacing */
a!textField(
  label: "Street Address",
  marginBelow: "STANDARD"
),
a!textField(
  label: "Apartment/Unit",
  marginBelow: "LESS"  /* Less spacing for related field */
),
a!columnsLayout(
  columns: {
    a!columnLayout(
      contents: {
        a!textField(label: "City", marginBelow: "STANDARD")
      }
    ),
    a!columnLayout(
      contents: {
        a!textField(label: "State", marginBelow: "STANDARD")
      }
    ),
    a!columnLayout(
      contents: {
        a!textField(label: "ZIP", marginBelow: "STANDARD")
      }
    )
  },
  marginBelow: "MORE"  /* More spacing after address group */
)
```

## Visual Hierarchy

Use spacing to create clear visual hierarchy:

1. **Page Sections**: `MORE` or `EVEN_MORE`
2. **Sub-sections**: `STANDARD` or `MORE`
3. **Form Fields**: `STANDARD`
4. **Related Items**: `LESS` or `STANDARD`
5. **Compact Groups**: `EVEN_LESS` or `LESS`

## Mobile Considerations

Appian handles responsive spacing automatically, but consider:
- On mobile, vertical spacing becomes more important
- Reduce spacing density for mobile forms
- Test on actual mobile devices
- Consider touch target sizes (min 44x44px)

## Best Practices

1. **Be Consistent**: Use the same spacing for similar components
2. **Default to STANDARD**: When in doubt, use STANDARD
3. **Group Related Items**: Use less spacing for related fields
4. **Separate Sections**: Use more spacing between distinct sections
5. **Avoid NONE**: Only use NONE when intentionally creating tight layouts
6. **Test Visual Hierarchy**: Step back and ensure logical grouping is clear
7. **Don't Over-space**: Too much spacing creates disconnect
8. **Don't Under-space**: Too little spacing creates clutter

## Common Mistakes

❌ **Don't**: Use NONE everywhere
```sail
a!textField(marginBelow: "NONE"),
a!textField(marginBelow: "NONE"),
a!textField(marginBelow: "NONE")
```

✅ **Do**: Use STANDARD for form fields
```sail
a!textField(marginBelow: "STANDARD"),
a!textField(marginBelow: "STANDARD"),
a!textField(marginBelow: "STANDARD")
```

❌ **Don't**: Inconsistent spacing
```sail
a!sectionLayout(marginBelow: "MORE"),
a!sectionLayout(marginBelow: "STANDARD"),
a!sectionLayout(marginBelow: "EVEN_MORE")
```

✅ **Do**: Consistent section spacing
```sail
a!sectionLayout(marginBelow: "MORE"),
a!sectionLayout(marginBelow: "MORE"),
a!sectionLayout(marginBelow: "MORE")
```

## Accessibility

- Sufficient spacing improves readability for all users
- Helps users with cognitive disabilities process information
- Provides breathing room for touch targets on mobile
- Reduces visual clutter and cognitive load
