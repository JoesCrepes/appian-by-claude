"""
Demo script showing how to use the Appian Assistant programmatically.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from appian_assistant.assistant import AppianAssistant
from appian_assistant.config import Config


def demo_basic_usage():
    """Demonstrate basic usage of the assistant."""
    print("=" * 70)
    print("APPIAN ASSISTANT DEMO - Basic Usage")
    print("=" * 70)

    # Initialize assistant in dry-run mode
    assistant = AppianAssistant(dry_run=True)

    # Example 1: Create a simple interface
    print("\n\nExample 1: Create a simple form interface")
    print("-" * 70)

    task1 = """
    Create an interface called "Contact Form" that collects:
    - Name (required)
    - Email (required, with validation)
    - Phone number (optional)
    - Message (required, multi-line)
    Include Submit and Cancel buttons.
    """

    result1 = assistant.process_task(task1, auto_approve=True)

    if result1["success"]:
        print("\n✓ Interface created successfully!")
        print(f"Generated code preview (first 500 chars):")
        print(result1["code"][:500])
    else:
        print("\n✗ Failed to create interface")

    # Example 2: Create an expression rule
    print("\n\nExample 2: Create an expression rule")
    print("-" * 70)

    task2 = """
    Create an expression rule called "CalculateDiscount" that takes a price
    and discount percentage, and returns the discounted price.
    """

    result2 = assistant.process_task(task2, auto_approve=True)

    if result2["success"]:
        print("\n✓ Expression rule created successfully!")

    # Example 3: View architecture summary
    print("\n\nExample 3: Architecture summary")
    print("-" * 70)

    summary = assistant.get_architecture_summary()
    print(f"\nTotal objects in index: {summary['total_objects']}")
    print("\nObjects by type:")
    for obj_type, count in summary.get("objects_by_type", {}).items():
        print(f"  {obj_type}: {count}")


def demo_dashboard_creation():
    """Demonstrate creating a KPI dashboard."""
    print("\n\n" + "=" * 70)
    print("APPIAN ASSISTANT DEMO - Dashboard Creation")
    print("=" * 70)

    assistant = AppianAssistant(dry_run=True)

    task = """
    Create a KPI dashboard interface called "Sales Performance Dashboard" with:

    Requirements:
    - 4 KPI cards showing: Total Revenue, Orders Count, Average Order Value, Customer Satisfaction
    - Each KPI should show the value prominently and include a small trend chart
    - Use appropriate colors (green for positive metrics, red for negative)
    - Responsive layout that works on mobile

    Acceptance Criteria:
    - Cards should be evenly spaced
    - Charts should be simple line or bar charts
    - Use STANDARD spacing between cards
    - Follow the KPI dashboard pattern from the component library
    """

    result = assistant.process_task(task, auto_approve=True)

    if result["success"]:
        print("\n✓ Dashboard created successfully!")
        print(f"\nSuggested patterns used: {result['intent'].suggested_patterns}")
        print(f"\nGenerated SAIL code length: {len(result['code'])} characters")

        # Show a preview
        print("\n--- SAIL Code Preview ---")
        print(result["code"][:1000])
        print("...")
    else:
        print("\n✗ Failed to create dashboard")


def demo_component_library():
    """Demonstrate how component library patterns are used."""
    print("\n\n" + "=" * 70)
    print("APPIAN ASSISTANT DEMO - Component Library Integration")
    print("=" * 70)

    assistant = AppianAssistant(dry_run=True)

    # List available patterns
    print("\nComponent patterns available:")
    pattern_path = assistant.config.paths.component_library / "patterns"

    if pattern_path.exists():
        for category in pattern_path.iterdir():
            if category.is_dir():
                print(f"\n  {category.name}/")
                for pattern in category.glob("*.md"):
                    print(f"    - {pattern.stem}")

    # Create interface using a pattern
    task = """
    Create a multi-step form interface called "Loan Application" with steps for:
    1. Applicant information
    2. Employment and income details
    3. Loan requirements
    4. Review and submit
    Follow the multi-step form pattern.
    """

    print(f"\n\nProcessing task that uses multi-step-form pattern...")
    result = assistant.process_task(task, auto_approve=True)

    if result["success"]:
        print("\n✓ Multi-step form created successfully!")
        print(f"Pattern guidance was applied from the component library")


if __name__ == "__main__":
    try:
        print("\n" + "=" * 70)
        print("  APPIAN ASSISTANT - DEMONSTRATION")
        print("=" * 70)
        print("\nThis demo shows the capabilities of the AI-Powered Appian")
        print("Development Assistant prototype.\n")
        print("Running in DRY RUN mode - no actual deployments will occur.")
        print("=" * 70)

        # Run demos
        demo_basic_usage()
        demo_dashboard_creation()
        demo_component_library()

        print("\n\n" + "=" * 70)
        print("DEMO COMPLETED")
        print("=" * 70)
        print("\nTo use the assistant interactively, run:")
        print("  python -m appian_assistant.cli interactive")
        print("\nOr process a specific task:")
        print('  python -m appian_assistant.cli process "Create an interface..."')
        print("=" * 70 + "\n")

    except Exception as e:
        print(f"\n\nError during demo: {e}")
        import traceback

        traceback.print_exc()
