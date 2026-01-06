# Development Guide

This document provides guidance for developers working on the Appian Assistant prototype.

## Development Setup

### Prerequisites
- Python 3.9+
- Git
- Text editor or IDE (VS Code recommended)
- API keys for testing (Anthropic or OpenAI)

### Initial Setup

1. **Clone and setup environment:**
   ```bash
   git clone <repository>
   cd appian-by-claude
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -e .  # Install in editable mode
   ```

2. **Configure for development:**
   ```bash
   cp .env.example .env
   # Add test API keys
   ```

3. **Run tests:**
   ```bash
   python tests/test_basic.py
   ```

## Project Architecture

### Module Organization

```
src/appian_assistant/
├── core/               # Core systems (no external deps)
│   ├── architecture_index.py
│   ├── task_parser.py
│   ├── templates.py
│   ├── xml_transformer.py
│   └── uuid_manager.py
├── generators/         # Code generation (depends on LLM)
│   ├── llm_client.py
│   └── sail_generator.py
├── deployment/         # Deployment logic
│   ├── appian_client.py
│   └── orchestrator.py
├── assistant.py       # Main orchestrator
├── cli.py            # CLI interface
└── config.py         # Configuration
```

### Key Design Patterns

**1. Dependency Injection**
- Pass dependencies to constructors
- Makes testing easier
- Example: `SAILGenerator(llm_client, component_library_path)`

**2. Factory Pattern**
- `create_llm_client()` creates appropriate LLM client
- Easy to add new providers

**3. Template Method**
- `TemplateManager` uses Jinja2 for XML generation
- Templates in `templates/v25.3/`

**4. Strategy Pattern**
- Different generators for different object types
- `SAILGenerator`, `ExpressionRuleGenerator`

## Adding Features

### Adding a New Object Type

Example: Adding support for Data Stores

1. **Add to enum** (`core/architecture_index.py`):
   ```python
   class AppianObjectType(str, Enum):
       # ... existing types ...
       DATA_STORE = "data_store"
   ```

2. **Create XML template** (`templates/v25.3/data_store.xml.j2`):
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <dataStore xmlns="...">
     <uuid>{{ uuid }}</uuid>
     <name>{{ name }}</name>
     <!-- ... -->
   </dataStore>
   ```

3. **Update template manager** (`core/templates.py`):
   ```python
   def _get_required_fields(self, object_type: AppianObjectType):
       required_by_type = {
           # ... existing types ...
           AppianObjectType.DATA_STORE: ["uuid", "name", "description"],
       }
   ```

4. **Add code generator** (if needed):
   ```python
   class DataStoreGenerator:
       def generate(self, requirements: str) -> str:
           # Generate data store configuration
           pass
   ```

5. **Update main assistant** (`assistant.py`):
   ```python
   def _generate_code(self, intent, analysis):
       # ... existing code ...
       elif intent.object_type == AppianObjectType.DATA_STORE:
           return self.datastore_generator.generate(...)
   ```

6. **Add tests**:
   ```python
   def test_data_store_generation():
       # Test the new functionality
       pass
   ```

### Adding a New Component Pattern

1. **Create markdown file** (`component-library/patterns/{category}/{pattern-name}.md`):
   ```markdown
   # Pattern Name

   ## Overview
   ...

   ## Design Constraints
   ...

   ## Sample SAIL Code
   ...
   ```

2. **Add keywords** (`core/task_parser.py`):
   ```python
   PATTERN_KEYWORDS = {
       # ... existing patterns ...
       "new-pattern": ["keyword1", "keyword2"],
   }
   ```

3. **Test pattern matching**:
   ```python
   intent = parser.parse("Create interface with new-pattern")
   assert "new-pattern" in intent.suggested_patterns
   ```

### Adding a New LLM Provider

1. **Implement LLMClient** (`generators/llm_client.py`):
   ```python
   class NewProviderClient(LLMClient):
       def __init__(self, api_key: str, model: str):
           # Initialize client
           pass

       def generate(self, prompt: str, ...) -> str:
           # Call provider API
           pass
   ```

2. **Update factory**:
   ```python
   def create_llm_client(provider, api_key, model):
       if provider == LLMProvider.NEW_PROVIDER:
           return NewProviderClient(api_key, model)
       # ...
   ```

3. **Add configuration**:
   ```python
   class LLMProvider(str, Enum):
       # ... existing ...
       NEW_PROVIDER = "new_provider"
   ```

## Testing Strategy

### Unit Tests

Test individual components:

```python
def test_component():
    # Arrange
    component = Component()

    # Act
    result = component.do_something()

    # Assert
    assert result == expected
```

### Integration Tests

Test component interactions:

```python
def test_workflow():
    parser = TaskParser()
    index = ArchitectureIndex(test_path)

    intent = parser.parse("Create interface...")
    # Test full workflow
```

### End-to-End Tests

Test complete task processing:

```python
def test_e2e():
    assistant = AppianAssistant(dry_run=True)
    result = assistant.process_task("Create interface...")
    assert result["success"]
```

### Manual Testing

Use the demo script:
```bash
python examples/demo.py
```

Or interactive mode:
```bash
appian-assistant interactive
```

## Code Style

### Python Style Guide

- Follow PEP 8
- Use type hints
- Docstrings for all public functions
- Maximum line length: 100 characters

Example:
```python
def process_task(self, task_description: str, auto_approve: bool = False) -> Dict[str, Any]:
    """
    Process a natural language task end-to-end.

    Args:
        task_description: Natural language description of the task
        auto_approve: Skip human review if True

    Returns:
        Dictionary with processing results including success status,
        generated code, XML, and deployment results
    """
    # Implementation
```

### Naming Conventions

- Classes: `PascalCase`
- Functions/methods: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Private methods: `_leading_underscore`

### Import Organization

```python
# Standard library
import json
from typing import Dict, List, Optional

# Third-party
from pydantic import BaseModel
from rich.console import Console

# Local
from .core.architecture_index import ArchitectureIndex
from .config import Config
```

## Debugging

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Inspect Generated Code

Generated code is returned in the result:
```python
result = assistant.process_task(task)
print(result["code"])
print(result["xml"])
```

### Dry Run Mode

Always test in dry-run mode first:
```python
assistant = AppianAssistant(dry_run=True)
```

### Common Issues

**Issue: "No LLM API key configured"**
- Check `.env` file has API key
- Verify key is valid
- Check provider setting matches key type

**Issue: "Template not found"**
- Verify template exists in `templates/v25.3/`
- Check object type spelling
- Ensure template filename matches pattern

**Issue: Generated code is invalid**
- Review the prompt construction
- Check pattern library is being loaded
- Adjust temperature (lower = more deterministic)
- Review LLM system prompt

## Contributing Guidelines

### Before Submitting

1. Run tests: `python tests/test_basic.py`
2. Check code style
3. Update documentation if needed
4. Add tests for new features

### Commit Messages

Format: `<type>: <description>`

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `test`: Tests
- `refactor`: Code refactoring
- `chore`: Maintenance

Examples:
```
feat: add support for data store objects
fix: correct UUID collision detection
docs: update installation instructions
test: add tests for task parser
```

### Pull Request Process

1. Create feature branch: `git checkout -b feature/description`
2. Make changes and commit
3. Push and create PR
4. Address review feedback
5. Merge when approved

## Performance Considerations

### Token Usage

- Architecture index reduces context size
- Only load relevant patterns
- Cache template compilation
- Use summary fields instead of full objects

### Caching

- Template manager caches compiled templates
- Architecture index persists to disk
- UUID registry cached in memory

### Optimization Tips

1. **Minimize LLM calls**: Batch operations where possible
2. **Use summaries**: Don't load full XML unless needed
3. **Index efficiently**: Use name_to_uuid map for fast lookups
4. **Validate early**: Check requirements before expensive operations

## Security Considerations

### API Keys

- Never commit `.env` to git
- Use environment variables
- Rotate keys regularly
- Different keys for dev/prod

### Code Generation

- Always review generated code
- Validate before deployment
- Use human review gates
- Test in dev environment first

### Deployment

- Start with dry-run mode
- Require approval for production
- Audit all deployments
- Implement rollback capability

## Future Development

### Priority Enhancements

1. **Complete object type support**
   - Record types
   - Process models
   - Integrations

2. **Enhanced parsing**
   - NLP instead of keywords
   - Entity extraction
   - Intent classification

3. **Testing**
   - Comprehensive test suite
   - Mock objects
   - Test data generation

4. **MCP Integration**
   - SAIL validation
   - Real-time syntax checking

### Long-term Goals

- Multi-object refactoring
- Automated testing generation
- Impact analysis visualization
- Self-healing capabilities

## Resources

### Appian Documentation
- [Appian Documentation](https://docs.appian.com/)
- [SAIL Language Reference](https://docs.appian.com/suite/help/latest/sail/)
- [Appian API Reference](https://docs.appian.com/suite/help/latest/API/)

### Development Tools
- [Anthropic API Docs](https://docs.anthropic.com/)
- [OpenAI API Docs](https://platform.openai.com/docs)
- [Jinja2 Documentation](https://jinja.palletsprojects.com/)
- [Click Documentation](https://click.palletsprojects.com/)

### Component Patterns
- [claude-code-sail-generation](https://github.com/tsuic/claude-code-sail-generation)

## Getting Help

- Review existing code and tests
- Check documentation
- Use demo scripts to understand workflow
- Test in dry-run mode first

## Changelog

Keep track of changes in this section or a separate CHANGELOG.md file.

### Version 0.1.0 (Prototype)
- Initial prototype implementation
- Core architecture components
- Basic object type support (Interface, Expression Rule, Constant)
- Component pattern library structure
- CLI interface
- Dry-run mode

---

Happy coding! 🚀
