import ast
import json
import subprocess
from pathlib import Path


IGNORED_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "build",
    "dist",
}


def get_git_info(repo_path: Path) -> dict:
    def run_git(command):
        result = subprocess.run(
            ["git", *command],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    return {
        "commit": run_git(["rev-parse", "HEAD"]),
        "branch": run_git(["branch", "--show-current"]),
        "working_tree": run_git(["status", "--porcelain"]),
    }


def analyze_python_file(file_path: Path, repo_path: Path) -> dict:
    relative_path = file_path.relative_to(repo_path).as_posix()

    result = {
        "path": relative_path,
        "module_docstring": None,
        "imports": [],
        "functions": [],
        "classes": [],
        "test_functions": [],
        "parse_error": None,
    }

    try:
        source = file_path.read_text(encoding="utf-8")
        tree = ast.parse(source)
    except Exception as exc:
        result["parse_error"] = str(exc)
        return result

    result["module_docstring"] = ast.get_docstring(tree)

    for node in tree.body:

        # Analyze imports
        if isinstance(node, (ast.Import, ast.ImportFrom)):

            if isinstance(node, ast.Import):
                names = [item.name for item in node.names]
            else:
                names = [node.module or ""]

            result["imports"].extend(names)

        # Analyze functions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

            function_info = {
                "name": node.name,
                "line": node.lineno,
                "docstring": ast.get_docstring(node),
                "parameters": [
                    arg.arg for arg in node.args.args
                ],
                "is_async": isinstance(node, ast.AsyncFunctionDef),
                "decorators": [
                    ast.unparse(decorator)
                    for decorator in node.decorator_list
                ],
            }

            if node.name.startswith("test_"):
                result["test_functions"].append(function_info)
            else:
                result["functions"].append(function_info)

        # Analyze classes
        elif isinstance(node, ast.ClassDef):

            class_info = {
                "name": node.name,
                "line": node.lineno,
                "docstring": ast.get_docstring(node),
                "decorators": [
                    ast.unparse(decorator)
                    for decorator in node.decorator_list
                ],
                "methods": [],
            }

            for child in node.body:

                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):

                    method_info = {
                        "name": child.name,
                        "line": child.lineno,
                        "parameters": [
                            arg.arg for arg in child.args.args
                        ],
                        "is_async": isinstance(child, ast.AsyncFunctionDef),
                        "decorators": [
                            ast.unparse(decorator)
                            for decorator in child.decorator_list
                        ],
                    }

                    class_info["methods"].append(method_info)

                    if child.name.startswith("test_"):
                        result["test_functions"].append({
                            "name": child.name,
                            "line": child.lineno,
                            "class_name": node.name,
                            "docstring": ast.get_docstring(child),
                            "parameters": [
                                arg.arg for arg in child.args.args
                            ],
                            "is_async": isinstance(child, ast.AsyncFunctionDef),
                            "decorators": [
                                ast.unparse(decorator)
                                for decorator in child.decorator_list
                            ],
                        })

            result["classes"].append(class_info)

    return result


def analyze_repository(repo_path: str) -> dict:

    repo = Path(repo_path).resolve()

    if not repo.exists():
        raise FileNotFoundError(
            f"Repository does not exist: {repo}"
        )

    python_files = []
    test_files = []
    analyzed_files = []

    for file_path in repo.rglob("*.py"):

        if any(part in IGNORED_DIRS for part in file_path.parts):
            continue

        relative_path = file_path.relative_to(repo).as_posix()

        if relative_path.startswith("tests/") or relative_path.startswith("test"):
            test_files.append(relative_path)

        else:
            python_files.append(relative_path)

        analyzed_files.append(
            analyze_python_file(file_path, repo)
        )

    report = {
        "repository": str(repo),

        "git": get_git_info(repo),

        "python_files": python_files,

        "test_files": test_files,

        "file_analysis": analyzed_files,

        "statistics": {

            "python_file_count": len(python_files),

            "test_file_count": len(test_files),

            "function_count": sum(
                len(item["functions"])
                for item in analyzed_files
            ),

            "class_count": sum(
                len(item["classes"])
                for item in analyzed_files
            ),

            "test_function_count": sum(
                len(item["test_functions"])
                for item in analyzed_files
            ),

            "parse_error_count": sum(
                item["parse_error"] is not None
                for item in analyzed_files
            ),
        },
    }

    return report


if __name__ == "__main__":

    target_repo = r"C:\CodeForge\repos\click"

    analysis = analyze_repository(target_repo)

    output_path = Path(
        r"C:\CodeForge\reports\repository_analysis.json"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(analysis, indent=2),
        encoding="utf-8",
    )

    print("Repository analysis completed!")

    print(
        json.dumps(
            analysis["statistics"],
            indent=2,
        )
    )

    print(f"\nReport saved to: {output_path}")