# Appian Component Pattern Library

This library contains curated component patterns for generating consistent, high-quality Appian SAIL interfaces. Each pattern combines natural language requirements with markdown definitions of interface components, ensuring generated interfaces adhere to design principles while respecting Appian's component limitations.

## Structure

```
component-library/
├── patterns/          # Complete interface patterns
│   ├── dashboards/   # Dashboard layouts and patterns
│   ├── forms/        # Form patterns and multi-step flows
│   ├── layouts/      # Layout patterns (master-detail, grids, etc.)
│   ├── data-display/ # Data visualization patterns
│   └── interactions/ # Interactive component patterns
├── components/        # Individual component specifications
└── design-principles/ # Design guidelines and best practices
```

## Pattern Format

Each pattern markdown file includes:

1. **Component Overview** - Purpose and use cases
2. **Design Constraints** - Appian-specific limitations
3. **SAIL Structure** - Recommended component hierarchy
4. **Configuration Options** - Parameterizable aspects
5. **Visual Examples** - Screenshots or descriptions
6. **Usage Guidelines** - When to use this pattern
7. **Related Patterns** - Complementary components
8. **Sample SAIL Code** - Validated implementation

## Usage

When the AI Assistant generates SAIL code, it:
1. Analyzes the requirements
2. Matches to relevant patterns
3. Loads pattern definitions
4. Generates code following the pattern's structure and guidelines
5. Validates against the pattern's constraints

## Contributing Patterns

New patterns can be added by:
1. Creating a markdown file following the standard format
2. Including validated SAIL code examples
3. Documenting design constraints and best practices
4. Adding to the appropriate subdirectory
