# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                            │
│  ┌────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │
│  │  CLI Interface │  │ Interactive Mode │  │ Programmatic API│ │
│  └────────┬───────┘  └────────┬─────────┘  └────────┬────────┘ │
│           └──────────────┬────┴───────────────────────┘         │
└──────────────────────────┼──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   APPIAN ASSISTANT (Orchestrator)                │
│  Coordinates all components, manages workflow, handles errors    │
└──────────┬────────────────────────────────────┬─────────────────┘
           │                                    │
           ▼                                    ▼
┌──────────────────────────────┐   ┌──────────────────────────────┐
│     TASK PROCESSING          │   │   ARCHITECTURE MANAGEMENT     │
│  ┌────────────────────────┐  │   │  ┌────────────────────────┐  │
│  │ Task Parser            │  │   │  │ Architecture Index     │  │
│  │ - NL understanding     │  │   │  │ - Object metadata      │  │
│  │ - Intent extraction    │  │   │  │ - Dependency tracking  │  │
│  │ - Pattern suggestion   │  │   │  │ - Impact analysis      │  │
│  └────────┬───────────────┘  │   │  └────────────────────────┘  │
│           │                   │   │                               │
│           ▼                   │   │  ┌────────────────────────┐  │
│  ┌────────────────────────┐  │   │  │ UUID Manager           │  │
│  │ Task Analyzer          │  │   │  │ - UUID generation      │  │
│  │ - Context gathering    │  │   │  │ - Collision prevention │  │
│  │ - Dependency check     │  │   │  │ - Registry management  │  │
│  │ - Approach recommend   │  │   │  └────────────────────────┘  │
│  └────────────────────────┘  │   │                               │
└──────────┬───────────────────┘   └───────────────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CODE GENERATION                             │
│  ┌────────────────────────┐    ┌───────────────────────────┐    │
│  │ Component Library      │───▶│  LLM Integration          │    │
│  │ - Pattern definitions  │    │  - Anthropic Claude       │    │
│  │ - Design guidelines    │    │  - OpenAI GPT             │    │
│  │ - SAIL examples        │    │  - Model-agnostic API     │    │
│  └────────┬───────────────┘    └──────────┬────────────────┘    │
│           │                               │                      │
│           │         ┌─────────────────────┘                      │
│           │         │                                            │
│           ▼         ▼                                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                  Code Generators                            │ │
│  │  ┌──────────────────┐  ┌──────────────────────────────┐   │ │
│  │  │ SAIL Generator   │  │ Expression Rule Generator    │   │ │
│  │  │ - Interface code │  │ - Expression logic           │   │ │
│  │  │ - Pattern-guided │  │ - Rule inputs                │   │ │
│  │  └──────────────────┘  └──────────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────┬───────────────────────────────────────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────────────────────────┐
│                      XML TRANSFORMATION                          │
│  ┌────────────────────────┐    ┌───────────────────────────┐    │
│  │ Template System        │───▶│  XML Transformer          │    │
│  │ - Jinja2 templates     │    │  - Code-to-XML            │    │
│  │ - Version-specific     │    │  - Metadata embedding     │    │
│  │ - Object type support  │    │  - Structure validation   │    │
│  └────────────────────────┘    └──────────┬────────────────┘    │
└────────────────────────────────────────────┼─────────────────────┘
                                             │
                                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DEPLOYMENT PIPELINE                           │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │               Deployment Orchestrator                       │ │
│  │  - Dependency ordering                                      │ │
│  │  - Plan validation                                          │ │
│  │  - Error handling                                           │ │
│  └────────┬───────────────────────────────────────┬────────────┘ │
│           │                                       │              │
│           ▼                                       ▼              │
│  ┌─────────────────────┐              ┌────────────────────┐    │
│  │ Human Review Gate   │              │ Appian Client      │    │
│  │ - Show changes      │              │ - API integration  │    │
│  │ - Request approval  │              │ - Deployment       │    │
│  │ - Allow rejection   │              │ - Error parsing    │    │
│  └─────────────────────┘              └────────┬───────────┘    │
└────────────────────────────────────────────────┼─────────────────┘
                                                 │
                                                 ▼
                                   ┌──────────────────────────┐
                                   │    Appian Instance       │
                                   │  - Object storage        │
                                   │  - Platform validation   │
                                   │  - Execution engine      │
                                   └──────────────────────────┘
```

## Data Flow

### Creating a New Interface

```
1. Natural Language Task
   "Create a KPI dashboard showing revenue and orders"
   │
   ├─▶ Task Parser
   │   ├─ Operation: CREATE
   │   ├─ Type: INTERFACE
   │   ├─ Name: (extracted)
   │   └─ Patterns: ["kpi-dashboard"]
   │
2. Context Gathering
   │
   ├─▶ Architecture Index
   │   ├─ Check existing objects
   │   ├─ Find dependencies
   │   └─ Impact analysis
   │
   ├─▶ Component Library
   │   ├─ Load kpi-dashboard.md
   │   └─ Get pattern guidelines
   │
3. Code Generation
   │
   ├─▶ LLM Client
   │   ├─ Build prompt with requirements
   │   ├─ Include pattern documentation
   │   ├─ Call LLM API
   │   └─ Parse response
   │
   ├─▶ SAIL Generator
   │   ├─ Apply patterns
   │   ├─ Clean generated code
   │   └─ Basic validation
   │
4. XML Transformation
   │
   ├─▶ UUID Manager
   │   └─ Generate/retrieve UUID
   │
   ├─▶ Template Manager
   │   ├─ Load interface.xml.j2
   │   └─ Prepare context
   │
   ├─▶ XML Transformer
   │   ├─ Render template
   │   ├─ Embed SAIL code
   │   └─ Add metadata
   │
5. Deployment
   │
   ├─▶ Deployment Orchestrator
   │   ├─ Create plan
   │   ├─ Validate dependencies
   │   └─ Order operations
   │
   ├─▶ Human Review (if enabled)
   │   ├─ Display changes
   │   └─ Get approval
   │
   ├─▶ Appian Client
   │   ├─ POST to import API
   │   ├─ Handle response
   │   └─ Parse errors
   │
6. Index Update
   │
   └─▶ Architecture Index
       ├─ Add new object
       ├─ Update dependencies
       └─ Save to disk
```

## Component Dependencies

```
┌───────────────────────────────────────────────────────────────┐
│ External Dependencies                                          │
├───────────────────────────────────────────────────────────────┤
│ - anthropic (LLM)                                             │
│ - openai (LLM)                                                │
│ - pydantic (Models)                                           │
│ - jinja2 (Templates)                                          │
│ - click (CLI)                                                 │
│ - rich (Terminal UI)                                          │
│ - lxml (XML Processing)                                       │
│ - requests (HTTP)                                             │
└───────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌───────────────────────────────────────────────────────────────┐
│ Application Layer                                              │
├───────────────────────────────────────────────────────────────┤
│ - AppianAssistant (orchestrator)                              │
│ - CLI (user interface)                                        │
│ - Config (configuration)                                      │
└───────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌───────────────────────────────────────────────────────────────┐
│ Service Layer                                                  │
├───────────────────────────────────────────────────────────────┤
│ - TaskParser                                                   │
│ - TaskAnalyzer                                                │
│ - SAILGenerator                                               │
│ - ExpressionRuleGenerator                                     │
│ - DeploymentOrchestrator                                      │
└───────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌───────────────────────────────────────────────────────────────┐
│ Infrastructure Layer                                           │
├───────────────────────────────────────────────────────────────┤
│ - ArchitectureIndex                                           │
│ - TemplateManager                                             │
│ - XMLTransformer                                              │
│ - UUIDManager                                                 │
│ - LLMClient                                                   │
│ - AppianClient                                                │
└───────────────────────────────────────────────────────────────┘
```

## File System Organization

```
appian-by-claude/
│
├── src/appian_assistant/         # Application code
│   ├── core/                      # Core business logic
│   │   ├── architecture_index.py  # Object metadata
│   │   ├── task_parser.py         # NL parsing
│   │   ├── templates.py           # Template system
│   │   ├── xml_transformer.py     # XML generation
│   │   └── uuid_manager.py        # UUID tracking
│   │
│   ├── generators/                # Code generation
│   │   ├── llm_client.py          # LLM abstraction
│   │   └── sail_generator.py      # SAIL generation
│   │
│   ├── deployment/                # Deployment logic
│   │   ├── appian_client.py       # API client
│   │   └── orchestrator.py        # Deployment orchestration
│   │
│   ├── assistant.py               # Main orchestrator
│   ├── cli.py                     # CLI interface
│   └── config.py                  # Configuration
│
├── templates/v25.3/              # XML templates
│   ├── interface.xml.j2
│   ├── expression_rule.xml.j2
│   └── constant.xml.j2
│
├── component-library/            # Pattern library
│   ├── patterns/
│   │   ├── dashboards/
│   │   ├── forms/
│   │   └── layouts/
│   ├── components/
│   └── design-principles/
│
├── data/                         # Runtime data (generated)
│   ├── architecture_index.json
│   └── uuid_registry.json
│
├── output/                       # Generated XML (generated)
│
├── examples/                     # Examples and demos
│   ├── example_tasks.md
│   └── demo.py
│
└── tests/                        # Test suite
    └── test_basic.py
```

## State Management

### Persistent State

```
┌─────────────────────────────┐
│ architecture_index.json     │
│ - All object metadata       │
│ - Dependencies              │
│ - Last modified             │
└─────────────────────────────┘

┌─────────────────────────────┐
│ uuid_registry.json          │
│ - UUID assignments          │
│ - Name-to-UUID mapping      │
│ - Object types              │
└─────────────────────────────┘
```

### Runtime State

```
┌─────────────────────────────┐
│ AppianAssistant instance    │
│ - Loaded architecture index │
│ - Template cache            │
│ - LLM client                │
│ - Configuration             │
└─────────────────────────────┘
```

## Extension Points

### Adding New Object Types

```
1. Define in AppianObjectType enum
   ↓
2. Create XML template
   ↓
3. Add to TemplateManager required fields
   ↓
4. Create generator (if special logic needed)
   ↓
5. Update assistant._generate_code()
   ↓
6. Test end-to-end
```

### Adding New Component Patterns

```
1. Create markdown file in component-library/
   ↓
2. Add keywords to task_parser.py
   ↓
3. Test pattern detection
   ↓
4. Verify LLM uses pattern
```

### Adding New LLM Providers

```
1. Implement LLMClient interface
   ↓
2. Add to LLMProvider enum
   ↓
3. Update create_llm_client factory
   ↓
4. Add configuration options
   ↓
5. Test generation
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ Security Layers                                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Input Validation                                         │
│     - Task description sanitization                          │
│     - Parameter validation                                   │
│                                                              │
│  2. Code Generation Safety                                   │
│     - Pattern-based templates                                │
│     - Syntax validation                                      │
│     - No arbitrary code execution                            │
│                                                              │
│  3. Human Review Gate                                        │
│     - Mandatory approval (configurable)                      │
│     - Show all changes                                       │
│     - Audit logging                                          │
│                                                              │
│  4. Deployment Controls                                      │
│     - Dry-run mode default                                   │
│     - Dependency validation                                  │
│     - Rollback capability                                    │
│                                                              │
│  5. Credential Management                                    │
│     - Environment variables                                  │
│     - No hardcoded secrets                                   │
│     - API key rotation support                               │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Performance Characteristics

### Token Usage
- Architecture index: **~100 tokens** (metadata only)
- Component patterns: **~1,000 tokens** per pattern
- Generation request: **~2,000-5,000 tokens** total

### Response Times
- Task parsing: **<1 second**
- LLM generation: **5-30 seconds**
- XML transformation: **<1 second**
- Deployment: **2-10 seconds** (actual) / **<1 second** (dry-run)
- **Total: 30-60 seconds** per task

### Resource Usage
- Memory: **~50-100 MB** typical
- Disk: **<1 MB** per object in index
- Network: **Minimal** (only LLM API and Appian API calls)

---

For implementation details, see [DEVELOPMENT.md](DEVELOPMENT.md)
For usage instructions, see [PROTOTYPE_README.md](PROTOTYPE_README.md)
