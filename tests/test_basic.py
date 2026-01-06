"""
Basic tests for the Appian Assistant prototype.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from appian_assistant.core.task_parser import TaskParser
from appian_assistant.core.architecture_index import ArchitectureIndex, AppianObject, AppianObjectType
from appian_assistant.core.templates import TemplateManager
from appian_assistant.core.uuid_manager import UUIDManager


def test_task_parser():
    """Test basic task parsing."""
    parser = TaskParser()

    # Test interface creation
    intent = parser.parse("Create an interface called 'Contact Form' with name and email fields")

    assert intent.operation.value == "create"
    assert intent.object_type == AppianObjectType.INTERFACE
    assert intent.object_name == "Contact Form"
    assert intent.confidence > 0.5

    print("✓ Task parser test passed")


def test_architecture_index():
    """Test architecture index operations."""
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        index_path = Path(f.name)

    try:
        index = ArchitectureIndex(index_path)

        # Add an object
        obj = AppianObject(
            uuid="test-uuid-123",
            name="TestInterface",
            object_type=AppianObjectType.INTERFACE,
            description="Test interface",
        )

        index.add_object(obj)
        index.save()

        # Retrieve it
        retrieved = index.get_object("TestInterface")
        assert retrieved is not None
        assert retrieved.name == "TestInterface"
        assert retrieved.uuid == "test-uuid-123"

        # Test by UUID
        retrieved_by_uuid = index.get_object("test-uuid-123")
        assert retrieved_by_uuid is not None
        assert retrieved_by_uuid.name == "TestInterface"

        print("✓ Architecture index test passed")

    finally:
        index_path.unlink(missing_ok=True)


def test_template_manager():
    """Test template management."""
    template_path = Path(__file__).parent.parent / "templates"

    if not template_path.exists():
        print("⊘ Template test skipped (templates directory not found)")
        return

    manager = TemplateManager(template_path, "25.3")

    # Test listing templates
    templates = manager.list_available_templates()
    assert len(templates) > 0

    print(f"✓ Template manager test passed (found {len(templates)} templates)")


def test_uuid_manager():
    """Test UUID management."""
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        registry_path = Path(f.name)

    try:
        manager = UUIDManager(registry_path)

        # Generate UUID
        uuid1 = manager.generate_uuid("TestObject", "interface")
        assert manager.validate_uuid(uuid1)

        # Retrieve it
        retrieved_uuid = manager.get_uuid("TestObject")
        assert retrieved_uuid == uuid1

        # Get object info
        info = manager.get_object_info(uuid1)
        assert info is not None
        assert info["name"] == "TestObject"
        assert info["type"] == "interface"

        print("✓ UUID manager test passed")

    finally:
        registry_path.unlink(missing_ok=True)


def test_xml_generation():
    """Test XML generation from templates."""
    template_path = Path(__file__).parent.parent / "templates"

    if not template_path.exists():
        print("⊘ XML generation test skipped (templates directory not found)")
        return

    from appian_assistant.core.xml_transformer import XMLTransformer

    manager = TemplateManager(template_path, "25.3")
    transformer = XMLTransformer(manager)

    # Generate interface XML
    xml = transformer.create_xml(
        object_type=AppianObjectType.INTERFACE,
        name="TestInterface",
        description="Test interface for unit test",
        code='a!textField(label: "Test")',
        uuid="test-uuid-456",
    )

    assert xml is not None
    assert "test-uuid-456" in xml
    assert "TestInterface" in xml
    assert 'a!textField(label: "Test")' in xml

    print("✓ XML generation test passed")


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("Running Appian Assistant Tests")
    print("=" * 60 + "\n")

    tests = [
        test_task_parser,
        test_architecture_index,
        test_template_manager,
        test_uuid_manager,
        test_xml_generation,
    ]

    passed = 0
    failed = 0

    for test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test_func.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test_func.__name__} error: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60 + "\n")

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
