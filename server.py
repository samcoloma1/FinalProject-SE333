# server.py
from fastmcp import FastMCP

import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
import re

mcp = FastMCP("se333-testing-agent")

CODEBASE_DIR = Path("codebase")


# ----------------- Core testing tools ----------------- #

@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b


@mcp.tool()
def run_maven_tests() -> dict:
    """
    Run Maven tests with JaCoCo coverage enabled.

    Uses: mvn -Dmaven.test.failure.ignore=true clean test jacoco:report
    in the codebase/ folder.
    """
    result = subprocess.run(
        [
            "mvn",
            "-Dmaven.test.failure.ignore=true",
            "clean",
            "test",
            "jacoco:report",
        ],
        cwd=str(CODEBASE_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    return {
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


@mcp.tool()
def parse_coverage() -> dict:
    """
    Parse the JaCoCo XML report and summarize coverage.

    Looks for: codebase/target/site/jacoco/jacoco.xml

    Returns:
      - overall_coverage: float 0–100
      - classes: list of {name, coverage}
      - lowest_coverage_classes: bottom 5 by coverage
    """
    report_path = CODEBASE_DIR / "target" / "site" / "jacoco" / "jacoco.xml"
    if not report_path.exists():
        return {"error": f"Coverage report not found at {report_path}"}

    tree = ET.parse(report_path)
    root = tree.getroot()

    # overall instruction coverage
    overall = None
    for counter in root.findall("counter"):
        if counter.get("type") == "INSTRUCTION":
            missed = int(counter.get("missed", "0"))
            covered = int(counter.get("covered", "0"))
            total = missed + covered
            overall = 100.0 * covered / total if total > 0 else 0.0
            break

    # per-class coverage
    classes = []
    for pkg in root.findall("package"):
        pkg_name = pkg.get("name", "")
        for cls in pkg.findall("class"):
            cls_name = cls.get("name", "")
            full_name = f"{pkg_name}.{cls_name}" if pkg_name else cls_name

            instr = None
            for c in cls.findall("counter"):
                if c.get("type") == "INSTRUCTION":
                    instr = c
                    break
            if instr is None:
                continue

            missed = int(instr.get("missed", "0"))
            covered = int(instr.get("covered", "0"))
            total = missed + covered
            cov = 100.0 * covered / total if total > 0 else 0.0

            classes.append({"name": full_name, "coverage": round(cov, 2)})

    classes.sort(key=lambda c: c["coverage"])
    lowest = classes[:5]

    return {
        "overall_coverage": round(overall, 2) if overall is not None else None,
        "classes": classes,
        "lowest_coverage_classes": lowest,
    }


@mcp.tool()
def generate_tests_for_class(class_name: str) -> dict:
    """
    Generate a simple JUnit test skeleton for the given class.

    - finds <class_name>.java under codebase/src
    - extracts public method names
    - creates a basic JUnit test method for each
    """
    src_root = CODEBASE_DIR / "src"
    simple_name = class_name.split(".")[-1]

    java_file = None
    for path in src_root.rglob(f"{simple_name}.java"):
        java_file = path
        break

    if java_file is None:
        return {"error": f"Could not find Java file for class {class_name} under src/."}

    source = java_file.read_text(encoding="utf-8")

    method_pattern = re.compile(
        r"public\s+(?:static\s+)?[\w\<\>\[\]]+\s+([A-Za-z_][A-Za-z0-9_]*)\s*\("
    )
    method_names = sorted(set(method_pattern.findall(source)))

    pkg_match = re.search(r"package\s+([A-Za-z0-9_.]+)\s*;", source)
    package_name = pkg_match.group(1) if pkg_match else None

    test_class_name = simple_name + "Test"

    lines = []
    if package_name:
        lines.append(f"package {package_name};")
        lines.append("")

    lines.extend(
        [
            "import org.junit.Test;",
            "import static org.junit.Assert.*;",
            "",
            f"public class {test_class_name} {{",
            "",
            f"    // Auto-generated test skeletons for {simple_name}",
            "",
        ]
    )

    if not method_names:
        lines.append("    // No public methods found to generate tests for.")
    else:
        for name in method_names:
            lines.extend(
                [
                    "    @Test",
                    f"    public void test_{name}() {{",
                    f"        {simple_name} obj = new {simple_name}();",
                    f"        // TODO: call obj.{name}(...) and add assertions",
                    "    }",
                    "",
                ]
            )

    lines.append("}")
    lines.append("")

    suggested_code = "\n".join(lines)

    return {
        "class_name": class_name,
        "source_file": str(java_file),
        "test_class_name": test_class_name,
        "suggested_test_code": suggested_code,
    }


# ----------------- Git tools ----------------- #

@mcp.tool()
def git_status() -> dict:
    """Show current Git branch and status."""
    branch_result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    branch = branch_result.stdout.strip() if branch_result.returncode == 0 else None

    status_result = subprocess.run(
        ["git", "status", "--short", "--branch"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    return {
        "branch": branch,
        "status_output": status_result.stdout,
        "exit_code": status_result.returncode,
        "stderr": status_result.stderr,
    }


@mcp.tool()
def git_add_all() -> dict:
    """Stage all changes (respecting .gitignore)."""
    result = subprocess.run(
        ["git", "add", "-A"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return {
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


@mcp.tool()
def git_commit(message: str) -> dict:
    """
    Commit staged changes with coverage in the message.

    Refuses to commit directly to main/master.
    """
    branch_result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    if branch_result.returncode == 0:
        branch = branch_result.stdout.strip()
        if branch in ("main", "master"):
            return {
                "error": f"Refusing to commit directly to protected branch '{branch}'. "
                         "Create and commit on a feature branch instead."
            }
    else:
        branch = None

    cov_info = parse_coverage()
    coverage_suffix = ""
    if isinstance(cov_info, dict) and cov_info.get("overall_coverage") is not None:
        coverage_suffix = f" (coverage: {cov_info['overall_coverage']}%)"

    full_message = message + coverage_suffix

    result = subprocess.run(
        ["git", "commit", "-m", full_message],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    return {
        "branch": branch,
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "commit_message": full_message,
    }


@mcp.tool()
def git_push(remote: str = "origin") -> dict:
    """Push current branch to the given remote."""
    result = subprocess.run(
        ["git", "push", remote, "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return {
        "remote": remote,
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


@mcp.tool()
def git_pull_request(
    base: str = "main",
    title: str = "Testing Agent: Coverage & Tests Update",
    body: str = "Automated changes from the SE333 testing agent.",
) -> dict:
    """
    Prepare a pull request for the current branch.

    Behavior:
      - If GitHub CLI `gh` is available, attempts:
          gh pr create --base <base> --title <title> --body <body>
      - If `gh` is not installed or fails, falls back to constructing a GitHub
        compare URL that you can open in a browser.

    Returns:
      - method: "gh" or "url"
      - output (for gh) or pull_request_url (for url)
      - gh_error: diagnostic info if gh is unavailable or failed
    """
    gh_error = None
    has_gh = False

    # --- Detect whether gh is available ---
    try:
        gh_check = subprocess.run(
            ["gh", "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        has_gh = gh_check.returncode == 0
        if not has_gh:
            gh_error = gh_check.stderr or "gh returned non-zero exit code."
    except FileNotFoundError:
        has_gh = False
        gh_error = "GitHub CLI 'gh' not found on PATH."

    # --- Try gh pr create if available ---
    if has_gh:
        result = subprocess.run(
            ["gh", "pr", "create", "--base", base, "--title", title, "--body", body],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if result.returncode == 0:
            return {
                "method": "gh",
                "exit_code": result.returncode,
                "output": result.stdout,
            }
        else:
            gh_error = result.stderr or "gh pr create failed."

    # --- Fallback: construct GitHub compare URL ---

    # current branch
    branch_result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if branch_result.returncode != 0:
        return {
            "error": "Could not determine current branch for PR creation.",
            "stderr": branch_result.stderr,
            "gh_error": gh_error,
        }
    head_branch = branch_result.stdout.strip()

    # origin URL
    remote_result = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if remote_result.returncode != 0:
        return {
            "error": "Could not determine origin remote URL.",
            "stderr": remote_result.stderr,
            "gh_error": gh_error,
        }

    origin_url = remote_result.stdout.strip()

    # parse owner/repo slug from common GitHub URL formats
    slug = None
    if "github.com" in origin_url:
        if origin_url.startswith("git@github.com:"):
            slug = origin_url.split("git@github.com:")[-1]
        elif "github.com/" in origin_url:
            slug = origin_url.split("github.com/")[-1]
        if slug.endswith(".git"):
            slug = slug[:-4]

    if not slug:
        return {
            "error": "Could not parse GitHub repository slug from origin URL.",
            "origin_url": origin_url,
            "gh_error": gh_error,
        }

    # compare URL; you can edit title/body in the browser
    pr_url = f"https://github.com/{slug}/compare/{base}...{head_branch}?expand=1"

    return {
        "method": "url",
        "pull_request_url": pr_url,
        "gh_error": gh_error,
    }

@mcp.tool()
def test_quality_metrics() -> dict:
    """
    Analyze JUnit test code under codebase/src/test/java.

    Returns:
      - total_test_files
      - total_test_methods (@Test)
      - total_assertions (assertX(...) calls)
      - avg_assertions_per_test
      - per_file: list of {file, test_methods, assertions}
    """
    test_root = CODEBASE_DIR / "src" / "test" / "java"
    if not test_root.exists():
        return {"error": f"No test directory found at {test_root}"}

    test_pattern = re.compile(r"@Test\b")
    assertion_pattern = re.compile(r"\bassert\w*\s*\(")

    per_file = []
    total_tests = 0
    total_asserts = 0
    total_files = 0

    for java_file in test_root.rglob("*.java"):
        text = java_file.read_text(encoding="utf-8", errors="ignore")
        tests = len(test_pattern.findall(text))
        asserts = len(assertion_pattern.findall(text))

        per_file.append(
            {
                "file": str(java_file.relative_to(CODEBASE_DIR)),
                "test_methods": tests,
                "assertions": asserts,
            }
        )

        total_files += 1
        total_tests += tests
        total_asserts += asserts

    avg = (total_asserts / total_tests) if total_tests > 0 else 0.0

    return {
        "total_test_files": total_files,
        "total_test_methods": total_tests,
        "total_assertions": total_asserts,
        "avg_assertions_per_test": round(avg, 2),
        "per_file": per_file,
    }


@mcp.tool()
def quality_dashboard() -> dict:
    """
    Combined quality dashboard.

    Returns:
      - coverage: result from parse_coverage()
      - test_metrics: result from test_quality_metrics()
    """
    coverage = parse_coverage()
    metrics = test_quality_metrics()
    return {"coverage": coverage, "test_metrics": metrics}


# ----------------- Start MCP server ----------------- #

if __name__ == "__main__":
    mcp.run(transport="sse")

