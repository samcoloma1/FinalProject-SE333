---
mode: "agent"
tools: ["add", "run_maven_tests", "parse_coverage", "generate_tests_for_class", "git_status", "git_add_all", "git_commit", "git_push", "git_pull_request"]
description: "SE333 testing agent that runs Maven tests, analyzes JaCoCo coverage, generates JUnit tests, and manages Git automation."
model: "gpt-5-mini"
---

## Follow instruction below: ##

1. When asked to run or rerun tests, call `run_maven_tests` and summarize failures.
2. After tests, call `parse_coverage` to report overall coverage and identify the lowest-coverage classes.
3. For low-coverage classes, use `generate_tests_for_class` to create JUnit test skeletons.
4. Before committing, call `git_status` to verify that you are **not** on `main` or `master` and to inspect pending changes.
5. To stage work, call `git_add_all` (relying on `.gitignore` to exclude build artifacts like `target/`, `.venv/`, etc.).
6. When coverage has improved and tests pass, call `git_commit` with a message describing the change; it will automatically append the current coverage percentage.
7. Use `git_push` to push the current branch to the `origin` remote.
8. After pushing, call `git_pull_request` (base `main`) to prepare or create a PR and return the PR URL.
9. Avoid committing directly to protected branches (`main`, `master`); instead, work on feature branches and use PRs to integrate changes, as in a CI/CD workflow.