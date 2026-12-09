# EBS Intelligence

## Oracle EBS Infrastructure Discovery & Configuration Audit Agent

**Project goal:** Build a LangChain agent that discovers mock Oracle
E-Business Suite (EBS) PROD and TEST environments, validates the
collected configuration, compares both environments, and prepares a
structured audit report. A human must approve the simulated publishing
action.

## 1. Scope and boundaries

Build this project using only the concepts covered in your six LangChain
notebooks:

-   Model integration: `init_chat_model`, provider-specific model
    classes, `.invoke()`, `.stream()`, `.batch()`, `max_concurrency`
-   Tools: `@tool`, `bind_tools`, tool calls, tool execution,
    `ToolMessage`
-   Messages: `SystemMessage`, `HumanMessage`, `AIMessage`,
    `ToolMessage`, message metadata, conversation history
-   Structured output: Pydantic `BaseModel`, `Field`, nested models,
    `TypedDict`, `Annotated`, `dataclass`, `with_structured_output()`,
    `include_raw`
-   Agents: `create_agent`, system prompts, registered tools
-   Middleware: `SummarizationMiddleware`, `InMemorySaver`, thread IDs,
    `HumanInTheLoopMiddleware`, `interrupt_on`,
    approval/rejection/editing, `Command`, `__interrupt__`

**Do not add:** SSH, Oracle connections, SQL, REST APIs, FastAPI, Flask,
databases, vector stores, RAG, Docker, custom LangGraph graphs, a
frontend, cloning, or remediation. Use mock Python data throughout this
learning project. Discovery, validation, comparison, and reporting are
the complete scope.

## 2. What the finished application does

A user should be able to ask:

-   Discover PROD.
-   Discover TEST.
-   Compare PROD and TEST.
-   Identify missing or inconsistent configuration.
-   Generate an infrastructure audit report.
-   Publish the report after human approval.

The agent should use tools for infrastructure facts and must not invent
missing values.

## 3. High-level architecture

``` text
User
 |
 v
EBS Intelligence agent (create_agent)
 |
 +-- Chat model
 +-- Discovery tools
 |    +-- check_connectivity
 |    +-- get_os_information
 |    +-- get_filesystem_information
 |    +-- get_oracle_information
 |    +-- get_ebs_configuration
 |    +-- get_database_configuration
 |
 +-- Completeness validation (ordinary Python function)
 +-- PROD / TEST comparison (ordinary Python function)
 +-- Structured audit report
 |
 +-- Middleware
      +-- Summarization
      +-- InMemorySaver and thread IDs
      +-- Human approval before publishing
```

## 4. Mock infrastructure data

Use the accompanying `sample_data.json` file as the source of mock data
for the two environments, `PROD` and `TEST`. Each environment contains
these top-level sections:

-   `environment`: the environment identifier, such as `PROD` or `TEST`
-   `server`: hostname, IP address, operating system, server role, CPU
    cores, and memory
-   `filesystems`: a list of filesystem entries, each with mount point,
    total size, used size, free size, and filesystem type
-   `oracle`: Oracle home, Oracle version, database name, SID, and
    listener port
-   `ebs`: EBS version, application top, common top, run filesystem,
    patch filesystem, and edition
-   `database`: database name, SID, database version, listener port,
    character set, and database role

The PROD and TEST data intentionally contain differences for later
comparison. The supplied data does not need an `environment_inventory`
key: `EnvironmentInventory` is a Pydantic model you will create to
represent and combine the existing sections for one environment.

Start with this JSON file as supplied. When you reach validation
exercises, you can deliberately make a copy with a missing value to
practise detecting incomplete discovery data. Do not connect to real
servers.

## 5. Data models to define

Use Pydantic models and useful `Field` descriptions to represent the
sections in `sample_data.json`. Keep the JSON key names consistent with
the model field names so the data is straightforward to map.

### `ServerInventory`

| Field | Meaning |
|---|---|
| `hostname` | Server hostname |
| `operating_system` | Operating system details |
| `ip_address` | Server IP address |
| `server_role` | Server role |
| `cpu_cores` | Number of CPU cores |
| `memory_gb` | Memory in GB |

The environment identifier is not part of this model. It belongs to the
overall environment inventory.

### `FilesystemInventory`

| Field | Meaning |
|---|---|
| `mount_point` | Mount point |
| `total_size_gb` | Total capacity |
| `used_size_gb` | Used capacity |
| `free_size_gb` | Available capacity |
| `filesystem_type` | Filesystem type |

One environment has multiple filesystem entries, so the overall
environment inventory should contain a list of `FilesystemInventory`
items.

### `OracleInventory`

| Field | Meaning |
|---|---|
| `oracle_home` | Oracle home path |
| `oracle_version` | Oracle version identifier |
| `database_name` | Database name |
| `sid` | Oracle System Identifier |
| `listener_port` | Listener port |

### `EBSInventory`

| Field | Meaning |
|---|---|
| `ebs_version` | Oracle EBS version |
| `application_top` | Application top path |
| `common_top` | Common top path |
| `run_file_system` | Run filesystem path |
| `patch_file_system` | Patch filesystem path |
| `edition` | Current edition information |

### `DatabaseInventory`

| Field | Meaning |
|---|---|
| `database_name` | Database name |
| `sid` | Oracle System Identifier |
| `database_version` | Database version identifier |
| `listener_port` | Listener port |
| `character_set` | Database character set |
| `database_role` | Database role, such as PRIMARY |

### `EnvironmentInventory`

Create this model yourself by combining the five sections above. It
represents one complete environment, either PROD or TEST.

| Field | What it should represent |
|---|---|
| `environment` | Environment identifier, such as PROD or TEST |
| `server` | One `ServerInventory` |
| `filesystems` | A list of `FilesystemInventory` entries |
| `oracle` | One `OracleInventory` |
| `ebs` | One `EBSInventory` |
| `database` | One `DatabaseInventory` |

This is a model you create to describe the combined structure. It does
not need to be a new key in `sample_data.json`; its fields correspond to
the existing JSON sections.

### Modelling exercises

-   Create the five section models: `ServerInventory`,
    `FilesystemInventory`, `OracleInventory`, `EBSInventory`, and
    `DatabaseInventory`, using `BaseModel`.
-   Add useful `Field` descriptions to their fields.
-   Create `EnvironmentInventory` as a nested model that combines those
    five section models and the environment identifier.
-   Create a suitable `TypedDict` to practise describing a dictionary's
    expected keys and value types.
-   Create a suitable `dataclass` to practise representing a simple
    infrastructure or audit data object.
-   Practise `Annotated` as shown in your notebook.
-   Try `with_structured_output()` with one of your Pydantic models.
-   Try `include_raw` and inspect the raw response and parsed result.

The `TypedDict`, `dataclass`, and `Annotated` exercises are for learning
the concepts; they do not need to replace the Pydantic inventory models
in the final application. Keep the models understandable and avoid
unnecessary schemas.

## 6. Discovery tools

Create these six tools with `@tool`. Give each a clear name,
description, and docstring.

  -----------------------------------------------------------------------
  Tool                                Responsibility
  ----------------------------------- -----------------------------------
  `check_connectivity`                Return whether the selected mock
                                      server is reachable

  `get_os_information`                Return OS and server information

  `get_filesystem_information`        Return filesystem and capacity
                                      information

  `get_oracle_information`            Return Oracle installation and
                                      database details

  `get_ebs_configuration`             Return EBS version and application
                                      filesystem configuration

  `get_database_configuration`        Return database configuration
                                      details
  -----------------------------------------------------------------------

Each tool must identify the target environment and read from the mock
data. Handle unknown environments clearly. Do not silently invent
missing values. Keep each tool focused on one discovery responsibility.

## 7. Build phases

Complete these phases in order. In particular, do not skip the manual
tool-calling exercise and jump straight to `create_agent`.

### Phase 1 --- Model integration

1.  Initialize a chat model using `init_chat_model`.
2.  Initialize a model using the provider-specific class covered in your
    notebook.
3.  Send a prompt using `.invoke()`.
4.  Try `.stream()` and inspect the response chunks.
5.  Prepare multiple independent prompts and try `.batch()`.
6.  Try `max_concurrency`.
7.  Record what each method returns and how the results differ.

**Milestone:** You can explain when to use `invoke`, `stream`, and
`batch`.

### Phase 2 --- Structured output and data modelling

1.  Create the five section models: `ServerInventory`, `FilesystemInventory`, `OracleInventory`, `EBSInventory`, and `DatabaseInventory`.
2.  Add useful `Field` descriptions.
3.  Create `EnvironmentInventory` to combine the five section models and the environment identifier.
4.  Practise `TypedDict`, `dataclass`, and `Annotated`.
5.  Use `with_structured_output()` with one model.
6.  Try `include_raw` and inspect the raw response and parsed result.

**Milestone:** You can represent infrastructure inventory as structured
data and explain the typing approaches covered in your notebook.

### Phase 3 --- Build and understand tools manually

1.  Create the six discovery tools using `@tool`.
2.  Inspect each tool's name, description, and arguments.
3.  Bind the tools to the model using `bind_tools()`.
4.  Ask: "Discover the PROD server's operating system."
5.  Inspect the returned `AIMessage` and its `tool_calls`.
6.  Extract the requested tool name and arguments.
7.  Execute the requested tool.
8.  Put the result in a `ToolMessage` with the correct `tool_call_id`.
9.  Send the updated messages back to the model.
10. Repeat until the model returns a normal response rather than another
    tool call.

**Milestone:** You can explain the complete tool-calling cycle without
`create_agent`.

### Phase 4 --- Build the agent

1.  Create an agent using `create_agent`.
2.  Register all six discovery tools.
3.  Write a system prompt defining EBS Intelligence's role and rules.
4.  Instruct it to use tools for infrastructure facts and never invent
    missing values.
5.  Ask it to discover PROD.
6.  Ask it to discover TEST.
7.  Inspect the messages returned by the agent.
8.  Identify the tools called and the results returned.
9.  Compare this with your manual tool-calling implementation.

**Milestone:** The agent selects and executes discovery tools based on
the user's request.

### Phase 5 --- Messages and conversation history

1.  Create a conversation using `SystemMessage` and `HumanMessage`.
2.  Inspect the model's `AIMessage`.
3.  Inspect tool-call information in an `AIMessage`.
4.  Inspect the corresponding `ToolMessage`.
5.  Understand the relationship between `tool_call_id` and the tool
    result.
6.  Inspect `name`, `id`, and `usage_metadata` where available.
7.  Pass a sequence of messages as conversation history.
8.  Ask a follow-up question that depends on an earlier turn.

**Milestone:** You can trace a conversation through user, model, and
tool messages.

### Phase 6 --- Persistence and summarization middleware

1.  Add `InMemorySaver` to the agent configuration as covered in your
    notebook.
2.  Create a thread ID.
3.  Invoke the agent with a configuration containing that thread ID.
4.  Send another request using the same thread ID.
5.  Check whether the agent can use information from the earlier turn.
6.  Start a second conversation using a different thread ID.
7.  Confirm the conversations are separate.
8.  Add `SummarizationMiddleware`.
9.  Configure it using the parameters covered in your notebook.
10. Create a longer conversation and observe when summarization occurs.
11. Ask about an earlier fact and inspect whether the relevant
    information remains available.

**Milestone:** You understand thread IDs, in-memory persistence, and
conversation summarization.

### Phase 7 --- Human approval before publishing

Create one additional tool named `publish_audit_report`. It should
simulate publishing only; it must not connect to an external service.

1.  Make the tool accept the prepared audit report.
2.  Add `HumanInTheLoopMiddleware` as covered in your notebook.
3.  Configure `interrupt_on` for the publishing tool.
4.  Ask the agent to prepare and publish a report.
5.  Inspect `__interrupt__`.
6.  Test approval.
7.  Test rejection.
8.  Test editing if supported by the middleware configuration in your
    notebook.
9.  Resume the interrupted operation using `Command`.
10. Confirm the simulated publishing action runs only after approval.

**Milestone:** You can explain how an interrupt pauses an action and how
the workflow resumes after a human decision.

### Phase 8 --- Validation, comparison, and reporting

Implement these as ordinary Python functions using the collected data.

#### D07 --- Validate discovery completeness

Check whether required information exists for each environment:

-   Hostname
-   Operating system
-   Filesystem details
-   Oracle home and version
-   EBS version
-   Required application filesystem paths

Return a clear list of missing or incomplete fields. Do not invent
values.

#### D08 --- Compare PROD and TEST

Compare:

-   Operating system
-   CPU and memory
-   Filesystem capacity
-   Oracle version and Oracle home
-   Database name and SID
-   EBS version
-   Application filesystem paths

Return a structured list of matching fields and differences.

#### D09 --- Generate the audit report

Prepare a structured report containing:

1.  Report title
2.  Discovery status
3.  PROD inventory
4.  TEST inventory
5.  Missing information
6.  PROD/TEST differences
7.  Findings that need attention
8.  Overall summary

Use the structured-output concepts from your notebooks to represent the
report.

**Milestone:** The application discovers both environments, validates
the data, compares them, and prepares a structured report.

## 8. Final integrated workflow

``` text
User requests an infrastructure audit
              |
              v
       EBS Intelligence
              |
              v
         Discover PROD
              |
              v
         Discover TEST
              |
              v
    Validate both inventories
              |
              v
      Compare PROD and TEST
              |
              v
      Generate structured report
              |
              v
       Request human approval
              |
        +-----+-----+
        |           |
      Approve      Reject
        |           |
        v           v
    Simulate      Stop the
    publishing    publishing action
```

The user must also be able to request discovery of only one environment
without forcing a PROD/TEST comparison.

## 9. Suggested project structure

This is only a simple organization suggestion. You may start in one
Python file and split it later.

``` text
ebs-intelligence/
|
+-- main.py
+-- mock_data.py
+-- models.py
+-- discovery_tools.py
+-- discovery_validation.py
+-- environment_comparison.py
+-- audit_report.py
+-- agent.py
|
+-- experiments/
     +-- model_integration.py
     +-- structured_output.py
     +-- manual_tool_calling.py
     +-- messages.py
     +-- middleware.py
```

## 10. Completion checklist

### Model integration

-   [ ] Initialize with `init_chat_model`.
-   [ ] Try the provider-specific model class from the notebook.
-   [ ] Use `.invoke()`.
-   [ ] Use `.stream()`.
-   [ ] Use `.batch()`.
-   [ ] Try `max_concurrency`.

### Structured output

-   [ ] Create `ServerInventory`.
-   [ ] Create `FilesystemInventory`.
-   [ ] Create `OracleInventory`.
-   [ ] Create `EBSInventory`.
-   [ ] Create `DatabaseInventory`.
-   [ ] Use `BaseModel` and useful `Field` descriptions.
-   [ ] Create `EnvironmentInventory` as a nested model combining the five section models.
-   [ ] Practise `TypedDict`.
-   [ ] Practise `dataclass`.
-   [ ] Practise `Annotated`.
-   [ ] Use `with_structured_output()`.
-   [ ] Inspect `include_raw`.

### Tools and agents

-   [ ] Create all six discovery tools.
-   [ ] Bind tools using `bind_tools()`.
-   [ ] Inspect `AIMessage.tool_calls`.
-   [ ] Execute a tool manually.
-   [ ] Return a `ToolMessage`.
-   [ ] Complete the manual tool-calling loop.
-   [ ] Build the agent using `create_agent`.
-   [ ] Register the tools and write the system prompt.
-   [ ] Discover PROD.
-   [ ] Discover TEST.

### Messages and middleware

-   [ ] Use `SystemMessage`, `HumanMessage`, `AIMessage`, and
    `ToolMessage`.
-   [ ] Understand `tool_call_id`.
-   [ ] Inspect message metadata.
-   [ ] Pass conversation history.
-   [ ] Add `InMemorySaver`.
-   [ ] Use thread IDs.
-   [ ] Add `SummarizationMiddleware`.
-   [ ] Test summarization with a longer conversation.

### Audit workflow and human approval

-   [ ] Implement D07 completeness validation.
-   [ ] Implement D08 PROD/TEST comparison.
-   [ ] Implement D09 structured report generation.
-   [ ] Create `publish_audit_report`.
-   [ ] Add `HumanInTheLoopMiddleware`.
-   [ ] Configure `interrupt_on`.
-   [ ] Inspect `__interrupt__`.
-   [ ] Test approval and rejection.
-   [ ] Test editing if supported by the covered configuration.
-   [ ] Resume with `Command`.
-   [ ] Verify publishing occurs only after approval.

## 11. Rules for working through the project

1.  Write the code yourself. Use assistance for explanations, hints, and
    debugging rather than asking for the complete solution.
2.  Build one small part at a time.
3.  Understand the manual tool loop before using `create_agent`.
4.  Use mock infrastructure data first.
5.  Do not add technologies or LangChain concepts outside the scope
    listed above.
6.  Do not implement cloning or remediation.
7.  Test failure cases: unknown environment, missing fields, and
    PROD/TEST differences.
8.  Explain each concept in your own words before moving on.

## 12. First coding session

Start with only these tasks:

1.  Create the project directory.
2.  Create `main.py` and `mock_data.py`.
3.  Add mock PROD and TEST server data.
4.  Initialize your chat model using the model-integration concept from
    your notebook.
5.  Create the `ServerInventory` Pydantic model.
6.  Use structured output to produce a `ServerInventory` from a short
    mock server description.
7.  Print and inspect the result.

**Stop after this first milestone.** Do not build all six tools yet.

You have completed the first milestone when you can explain:

-   How the model is initialized.
-   What `.invoke()` returns.
-   What your Pydantic model describes.
-   How structured output relates to that model.
-   How to access fields in the parsed result.

Then continue through the phases in order.
