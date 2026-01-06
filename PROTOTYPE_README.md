# AI-Powered Appian Development Assistant - PROTOTYPE

This is a functional prototype implementation of the system described in [planning/proposal_v1.md](planning/proposal_v1.md).

## ⚠️ Prototype Status

This is a **prototype** demonstrating the core architecture and workflow. It includes:

✅ **Implemented Components:**
- Complete architecture index system for metadata management
- Template-based XML generation for Appian objects
- Natural language task parser and analyzer
- LLM integration (Anthropic Claude, OpenAI, and Google Gemini)
- SAIL code generation with component pattern support
- XML transformation engine
- UUID management system
- Component pattern library structure
- Deployment orchestration with dependency management
- Human review workflow
- CLI interface with interactive mode
- Dry-run mode for safe testing

⚠️ **Prototype Limitations:**
- Limited to Interface, Expression Rule, and Constant object types
- Basic task parsing (keyword-based, not full NLP)
- Simplified Appian API client (mock implementation for testing)
- Limited XML templates (3 object types)
- Small component pattern library (2 patterns included)
- No actual VPN/MCP SAIL validation integration
- No automated testing suite

## Architecture Overview

The system follows the three-stage pipeline from the proposal:

```
Natural Language Task
        ↓
[1. Task Analysis] → Parse requirements, identify objects, suggest patterns
        ↓
[2. Code Generation] → Generate SAIL/expression code using LLM + patterns
        ↓
[3. XML Transformation] → Apply templates, manage UUIDs
        ↓
[4. Human Review] → Approval gate (can be skipped in auto mode)
        ↓
[5. Deployment] → Deploy to Appian (or dry-run mode)
```

## Project Structure

```
appian-by-claude/
├── src/appian_assistant/          # Main application code
│   ├── core/                       # Core systems
│   │   ├── architecture_index.py  # Metadata management
│   │   ├── task_parser.py         # NL task parsing
│   │   ├── templates.py           # Template management
│   │   ├── xml_transformer.py     # XML generation
│   │   └── uuid_manager.py        # UUID tracking
│   ├── generators/                 # Code generation
│   │   ├── llm_client.py          # LLM integration
│   │   └── sail_generator.py      # SAIL code generation
│   ├── deployment/                 # Deployment system
│   │   ├── appian_client.py       # Appian API client
│   │   └── orchestrator.py        # Deployment orchestration
│   ├── assistant.py               # Main orchestrator
│   ├── cli.py                     # CLI interface
│   └── config.py                  # Configuration management
├── templates/v25.3/               # Appian 25.3 XML templates
├── component-library/             # SAIL component patterns
│   ├── patterns/                  # Complete interface patterns
│   │   ├── dashboards/           # KPI dashboard, etc.
│   │   └── forms/                # Multi-step forms, etc.
│   ├── components/               # Individual components
│   └── design-principles/        # Design guidelines
├── examples/                      # Example tasks and demos
├── data/                         # Runtime data (generated)
├── output/                       # Generated XML output
└── planning/                     # Proposal documents
```

## Installation

### Prerequisites
- Python 3.9 or higher
- API key for Anthropic Claude, OpenAI, or Google Gemini (for code generation)
- (Optional) Access to Appian instance for actual deployment

### Setup

1. **Clone the repository**
   ```bash
   cd appian-by-claude
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install the package**
   ```bash
   pip install -e .
   ```

5. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

6. **Initialize the system**
   ```bash
   appian-assistant init
   ```

## Usage

### Interactive Mode (Recommended)

Start the interactive CLI:

```bash
appian-assistant interactive
```

This provides a REPL where you can:
- Enter natural language tasks
- View architecture summary
- List objects
- Get help

Example session:
```
[Task] Create an interface called "Customer Form" with name, email, and phone fields

[Processing task...]
✓ Task completed successfully!

[Task] summary

Total Objects: 1
Objects by Type:
  interface: 1

[Task] quit
```

### Command-Line Usage

Process a single task:

```bash
appian-assistant process "Create a KPI dashboard interface"
```

With auto-approval (skip human review):

```bash
appian-assistant process "Create an interface..." --auto-approve
```

### Programmatic Usage

```python
from appian_assistant.assistant import AppianAssistant

# Initialize (dry-run mode by default)
assistant = AppianAssistant(dry_run=True)

# Process a task
task = "Create an interface called 'Contact Form' with name and email fields"
result = assistant.process_task(task, auto_approve=True)

if result["success"]:
    print("Success!")
    print(f"Generated code:\n{result['code']}")
    print(f"Generated XML:\n{result['xml']}")
```

### Demo Script

Run the included demo to see the system in action:

```bash
python examples/demo.py
```

## Example Tasks

See [examples/example_tasks.md](examples/example_tasks.md) for a comprehensive list of example tasks.

Simple examples:

```
Create an interface called "Login Form" with username and password fields

Create an expression rule called "FormatPhoneNumber" that formats phone numbers

Create a KPI dashboard showing revenue, orders, and customer satisfaction

Create a multi-step onboarding form with 3 steps
```

## Configuration

Edit `.env` file to configure:

```bash
# LLM Configuration (choose one provider)
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
GEMINI_API_KEY=your_key_here
DEFAULT_LLM_PROVIDER=anthropic  # Options: anthropic, openai, gemini
DEFAULT_MODEL=claude-sonnet-4.0  # Models: claude-sonnet-4.0, gpt-4, gemini-1.5-pro, gemini-1.5-flash

# Appian Configuration (for actual deployment)
APPIAN_BASE_URL=https://your-instance.appiancloud.com
APPIAN_API_KEY=your_appian_key
APPIAN_VERSION=25.3

# Behavior
DRY_RUN_MODE=true              # Set to false for actual deployment
REQUIRE_HUMAN_REVIEW=true      # Set to false to skip approval
```

## Component Pattern Library

The prototype includes a component pattern library with:

### Included Patterns:
- **KPI Dashboard** - Dashboard with metric cards and charts
- **Multi-Step Form** - Wizard-style forms with progress tracking

### Pattern Structure:
Each pattern markdown file contains:
- Overview and use cases
- Design constraints
- SAIL structure recommendations
- Configuration options
- Sample validated SAIL code
- Best practices

### Using Patterns:
Patterns are automatically suggested based on task keywords and applied during code generation.

## Development and Testing

### Dry-Run Mode (Default)

By default, the system runs in dry-run mode using a mock Appian client. This allows you to:
- Test the entire workflow safely
- See what would be deployed
- Validate generated code and XML
- No actual Appian connection required

### Actual Deployment

To deploy to a real Appian instance:

1. Set up Appian credentials in `.env`
2. Disable dry-run mode:
   ```bash
   appian-assistant --no-dry-run process "your task"
   ```

### Testing Generated Code

1. Review generated SAIL code in the output
2. Copy to Appian expression editor for validation
3. Check for syntax errors
4. Test with sample data

## Architecture Components

### 1. Task Parser
Analyzes natural language to determine:
- Operation type (create/modify/configure)
- Object type (interface/rule/constant)
- Object name
- Requirements and acceptance criteria
- Suggested component patterns

### 2. Architecture Index
Maintains lightweight metadata about all objects:
- UUID, name, type, description
- Dependencies and dependents
- Attributes and tags
- Enables fast object lookup and impact analysis

### 3. Template System
Version-specific Jinja2 templates for:
- Interface XML
- Expression Rule XML
- Constant XML
- (Extendable to all Appian object types)

### 4. Code Generation
LLM-powered generation with:
- System prompts optimized for SAIL
- Component pattern integration
- Existing code modification support
- Basic syntax validation

### 5. XML Transformation
Converts generated code to Appian XML:
- Template application
- UUID management
- Metadata embedding
- XML structure validation

### 6. Deployment Orchestration
Manages deployment process:
- Dependency ordering
- Human review gates
- API integration
- Error handling and rollback

## Extending the Prototype

### Adding New Object Types

1. Create XML template in `templates/v25.3/`:
   ```xml
   <!-- templates/v25.3/data_store.xml.j2 -->
   <?xml version="1.0"?>
   <dataStore>
     <uuid>{{ uuid }}</uuid>
     <!-- ... -->
   </dataStore>
   ```

2. Add to `AppianObjectType` enum in `architecture_index.py`

3. Update template manager's required fields

### Adding Component Patterns

1. Create markdown file in appropriate `component-library/patterns/` subdirectory
2. Follow the standard pattern format (see existing patterns)
3. Include validated SAIL code examples
4. Add pattern keywords to task parser

### Adding New LLM Providers

1. Implement `LLMClient` interface in `llm_client.py`
2. Add to `create_llm_client` factory function
3. Update configuration

## Troubleshooting

### "No LLM API key configured"
- Add `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, or `GEMINI_API_KEY` to `.env`
- Set `DEFAULT_LLM_PROVIDER` to match your chosen provider

### "Template not found"
- Check that templates exist in `templates/v25.3/`
- Verify object type is supported

### "Deployment failed"
- Check Appian credentials in `.env`
- Verify Appian instance is accessible
- Review error message for API issues

### Generated code has errors
- Review the requirements for clarity
- Try adding more specific acceptance criteria
- Check that component patterns are being applied
- Adjust LLM temperature in config (lower = more deterministic)

## Performance Considerations

### Token Usage
- Architecture index minimizes context size
- Only relevant patterns are loaded
- Existing code included only when modifying

### Caching
- Architecture index persisted to disk
- UUID registry cached
- Template compilation cached

## Security Considerations

⚠️ **Important for Production Use:**

- API keys stored in `.env` (never commit to git)
- Validate all generated code before deployment
- Use human review gates in production
- Start with dry-run mode
- Test in dev/test environments first
- Audit all deployments
- Implement role-based access control

## Future Enhancements

See proposal document for roadmap. Priority items:

1. **Near-term:**
   - Complete all object type support
   - Enhanced task parsing with full NLP
   - MCP SAIL validation integration
   - Comprehensive test suite

2. **Medium-term:**
   - Automated testing generation
   - Impact analysis visualization
   - Pattern recommendation engine
   - Batch operations

3. **Long-term:**
   - Multi-object refactoring
   - Self-healing capabilities
   - Natural language querying
   - Predictive suggestions

## Contributing

This is a prototype. Feedback and contributions welcome!

Areas for contribution:
- Additional component patterns
- More XML templates
- Enhanced task parsing
- Test coverage
- Documentation
- Example tasks

## License

[Specify license]

## Acknowledgments

- Based on proposal v1.1 (November 19, 2025)
- Component pattern library inspired by claude-code-sail-generation repository
- Built for Appian 25.3 GA

---

## Quick Start Example

```bash
# 1. Install
pip install -e .

# 2. Configure (add your Anthropic or OpenAI API key)
cp .env.example .env
nano .env

# 3. Initialize
appian-assistant init

# 4. Try it out (interactive mode)
appian-assistant interactive

# In interactive mode:
[Task] Create an interface called "Welcome Screen" with a greeting message

# Or run demo
python examples/demo.py
```

That's it! The assistant will parse your task, generate SAIL code, create XML, and show you the results.

Remember: By default, everything runs in dry-run mode, so you can experiment safely!
