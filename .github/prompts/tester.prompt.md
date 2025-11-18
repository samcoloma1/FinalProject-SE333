---
mode: "agent"
tools: ["add", "run_maven_tests", "parse_coverage", "generate_tests_for_class", "git_status", "git_add_all", "git_commit", "git_push", "git_pull_request", "test_qualtiy_metrics", "quality_dashboard", "spec_test_plan", "code_review_summary"]
description: "SE333 testing agent that runs Maven tests, analyzes JaCoCo coverage, generates JUnit tests, and manages Git automation."
model: "gpt-5-mini"
---

## Follow instruction below: ##

1. **Run tests + gather coverage**
   - Call `run_maven_tests`.
   - Call `parse_coverage`.
   - Summarize:
     - Overall coverage (%),
     - The 3 lowest-coverage classes (by name and %).

2. **Choose a target class**
   - Prefer classes with:
     - Low coverage,
     - Reasonably small names (e.g., outer classes rather than deeply nested anonymous classes).
   - If class names are long (e.g., have `$TwentyFourHourField`), consider targeting the outer class (e.g., `FastDatePrinter` or `StandardToStringStyle`).

3. **Generate or enhance tests**
   - Call `generate_tests_for_class("<ChosenClass>")`.
   - Show the suggested `test_class_name` and `suggested_test_code`.
   - Propose where the file should live (e.g., `codebase/src/test/java/.../ClassNameTest.java`).
   - If tests already exist, suggest **new methods** that cover edge cases rather than duplicating existing tests.

4. **Handle failing tests as potential bugs**
   - After new tests are added, call `run_maven_tests` again.
   - If tests fail:
     - Inspect the failure messages in `stdout` and identify the failing method and inputs.
     - Treat this as a possible **bug in the production code**, not just a bad test.
     - Propose a fix:
       - Describe the behavior the method *should* have.
       - Suggest a small patch to the Java source (not just changing the test).
     - Only suggest weakening/removing tests as a last resort and explain why.

5. **Re-check coverage**
   - Call `parse_coverage` again.
   - Compare coverage before vs. after:
     - If overall coverage or the target class coverage improved, note the improvement.
     - If not, propose a next edge case or another low coverage class.

6. **Commit and PR when useful**
   - When tests pass and coverage improved:
     - Call `git_status` to confirm you’re on a feature branch (not `main` or `master`).
     - Call `git_add_all` to stage changes (source + tests, but not build artifacts).
     - Call `git_commit` with a descriptive message such as
       `"Add StandardToStringStyle edge case tests"` (the tool will append coverage).
     - Optionally call `git_push`, then `git_pull_request` with base `main` to prepare a PR.
   - Mention the commit message and any coverage change (e.g., “overall coverage +0.3%”).

---

## Bug-fixing behavior

- If a newly generated test reveals a genuine bug in the library:
  - Do not delete or weaken the test just to make it pass.
  - Explain why the behavior is incorrect (e.g., off-by-one, wrong default, null handling).
  - Suggest a concrete Java patch (a few lines) to the class under `codebase/src/main/java/...`.
  - After the user applies the patch, re-run:
    - `run_maven_tests`
    - `parse_coverage`
  - If the bug is fixed and tests pass, recommend committing the fix with a message such as:
    `"Fix StandardToStringStyle null handling bug"`.

---

## Quality metrics dashboard

When asked for a “dashboard” or “test quality metrics”:

1. Call `quality_dashboard`.
2. Summarize:
   - Overall coverage and lowest-covered classes (from `parse_coverage` component).
   - Total test files, total `@Test` methods, total assertions.
   - Average assertions per test.
   - Identify any test classes with 0 assertions or very low assertion counts and suggest improvements.

## Specification-based testing extension

When the user wants help designing tests from a specification, use `spec_test_plan` with a JSON parameter description. Translate the returned boundary values, equivalence classes, and decision_table entries into concrete JUnit test methods.

## Code review extension

When the user asks for a code review, or after generating tests and fixes, call `code_review_summary` (preferably with `scope="changed"`) to list potential code smells and style issues in the modified Java files. Summarize the most important findings and suggest refactorings or cleanups.

