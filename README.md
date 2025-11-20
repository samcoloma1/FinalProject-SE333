## Overview

This project implements AI-driven testing agent using MCP to automate software testing workflows over a real Java/Maven codebase.  
The agent runs as a local MCP server and integrates directly with the AI VS Code Chat environment to support:

- Automated test execution and coverage analysis
- JUnit test generation for low-coverage classes
- Intelligent iteration cycle to improve tests
- Git automation (commit, push, PR)
- Quality metrics dashboard
- Specification-based testing & static code review (creative extensions)

This README serves as a **complete technical manual** for installation, usage, workflow, and troubleshooting.

---

# Installation & Configuration Guide

## **1. Clone & Environment Setup**
```bash
git clone https://github.com/samcoloma1/FinalProject-SE333.git
cd FinalProject-SE333
uv init
uv venv
source .venv/bin/activate     # On Windows: .venv\Scripts\activate
```

## **2. Install Dependencies**
```bash
uv add mcp[cli] httpx fastmcp
```

## **3. Start MCP server**
```bash
python server.py
```

Expected output:
```
Starting MCP server 'se333-testing-agent' with transport 'sse'
Running on http://127.0.0.1:8000/sse
```

## **4. Connect from VS Code**
1. Open Command Palette — `Ctrl+Shift+P`
2. Search → **MCP: Add Server**
3. URL: `http://127.0.0.1:8000/sse`
4. Name: `se333-testing-agent`
5. In chat, type:  
```text
/tools
```
All tools should appear.

---

# MCP Tool / API Documentation

Below are the core tools and APIs implemented in the MCP server.

---

## **Testing & Coverage Tools**

| Tool | Description | Inputs | Outputs | Example Command |
|-------|------------|---------|-----------|-------------------|
| `run_maven_tests()` | Runs maven test suite with JaCoCo enabled | none | passes/fails summary | `run_maven_tests` |
| `parse_coverage()` | Reads jacoco.xml & identifies lowest-coverage classes | none | coverage % + list of classes | `parse_coverage` |
| `generate_tests_for_class(class_name)` | Generates JUnit tests for specified class | `class_name` string | test file written into codebase | `generate_tests_for_class("StandardToStringStyle")` |
| `quality_dashboard()` | Produces global metrics summary | none | report of coverage + assertions | `quality_dashboard` |

### **Example interaction**
```text
Run run_maven_tests then parse_coverage and show lowest coverage classes
```

---

## **Git Automation Tools**

| `git_status()` | Status of working tree | none | `git_status` |
| `git_add_all()` | Adds all non-ignored files | none | `git_add_all` |
| `git_commit(message)` | Creates standardized commit | `message` | `git_commit("add new tests")` |
| `git_push(remote)` | Push current branch | `"origin"` default | `git_push` |
| `git_pull_request(base)` | Opens PR against main | `"main"` | `git_pull_request("main")` |

---

## Creative Extension Tools (Phase 5)

### **spec_test_plan**
Generates boundary values, equivalence classes & decision-table testing combinations.

**Input Example**
```json
[
  {"name":"age","type":"int","min":0,"max":120,"special":[-1,121]},
  {"name":"status","type":"enum","values":["NEW","ACTIVE","SUSPENDED"]}
]
```

**Output Example**
```
boundary_values: [-1,0,1,119,120,121]
equivalence_classes: below_range / valid_mid_range / above_range
decision_table: {age:-1,status:NEW}, {age:60,status:ACTIVE}, {age:121,status:SUSPENDED}
```

---

### **code_review_summary**
Automated static analysis & code-smell reporting.

**Example Query**
```text
Use code_review_summary with scope "changed" and summarize results
```

**Example Output**
```
Long methods (195 lines): SerializationUtils
TODO comments: StringEscapeUtils
System.out.println debug prints: Fraction.java
If-statements without braces: RandomStringUtils
```

---

# Results Summary

### Test Coverage
```
Overall coverage: 94%
Lowest coverage classes:
- FastDatePrinter$TwentyFourHourField (29.41%)
- FastDatePrinter$TwelveHourField (29.41%)
- StandardToStringStyle (32.17%)
```

### Test quality metrics
```
Total test files: 130
Total @Test methods: 2,247
Total assertions: 13,158
Average assertions/test: 5.86
```

---

# Troubleshooting & FAQ

| `address already in use :8000` | another MCP server running | kill process or change port in server.py |
| `/tools not showing in VS Code` | server not fully running or SSE failed | restart VS Code AND restart server |
| agent can't push | branch not created or remote not set | `git checkout -b feature/testing-agent` |
| JaCoCo report missing | incompatible Java version | run with JDK17 or skip coverage |
| PR tool fails | missing GitHub token | use system credential helper |

### **Quick Reset Commands**
```bash
pkill -f server.py
git checkout -b feature/testing-agent
python server.py
```

---

# Deliverable Completion

| Setup & environment | complete |
| Testing & coverage tools |  implemented |
| Test-generation pipeline |  complete |
| Git MCP tools |  complete |
| Intelligent iteration |  demonstrated |
| Creative extensions |  spec_test_plan + code_review_summary |
| Tech documentation (README) | **✔ includes API docs + install + troubleshooting** |

---

# Final Remarks

This project demonstrates a real, functioning AI-augmented software testing workflow, automatically performing testing tasks that are normally manual:

- Running and analyzing test coverage
- Generating new JUnit tests
- Suggesting improvements & reviewing code
- Handling git workflows and PR creation