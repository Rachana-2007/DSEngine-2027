import os
import shutil
import subprocess
import tempfile
import time


def run_java_code(code: str, test_cases: list, timeout_sec: int = 5) -> dict:
    """Compiles Java code (expects public class Main) and runs it against each test case."""
    temp_dir = tempfile.mkdtemp(prefix="mydsa_java_")
    java_file = os.path.join(temp_dir, "Main.java")

    try:
        with open(java_file, "w", encoding="utf-8") as f:
            f.write(code)

        # Compile with javac
        compile_proc = subprocess.run(
            ["javac", "Main.java"],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            timeout=15,
        )

        if compile_proc.returncode != 0:
            return {
                "compiled": False,
                "compileError": compile_proc.stderr or compile_proc.stdout or "Compilation failed.",
                "results": [],
                "allPassed": False,
            }

        results = []
        all_passed = True

        for idx, tc in enumerate(test_cases):
            tc_input = tc.get("input", "")
            expected = (tc.get("expectedOutput", "") or "").strip()
            start = time.perf_counter()
            try:
                run_proc = subprocess.run(
                    ["java", "Main"],
                    cwd=temp_dir,
                    input=tc_input,
                    capture_output=True,
                    text=True,
                    timeout=timeout_sec,
                )
                elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
                actual = (run_proc.stdout or "").strip()
                stderr = (run_proc.stderr or "").strip()
                passed = run_proc.returncode == 0 and actual == expected
                if not passed:
                    all_passed = False

                results.append(
                    {
                        "index": idx + 1,
                        "input": tc_input,
                        "expectedOutput": expected,
                        "actualOutput": actual,
                        "stderr": stderr,
                        "passed": passed,
                        "timeMs": elapsed_ms,
                    }
                )
            except subprocess.TimeoutExpired:
                all_passed = False
                results.append(
                    {
                        "index": idx + 1,
                        "input": tc_input,
                        "expectedOutput": expected,
                        "actualOutput": "",
                        "stderr": f"Time Limit Exceeded ({timeout_sec}s)",
                        "passed": False,
                        "timeMs": timeout_sec * 1000,
                    }
                )

        return {
            "compiled": True,
            "compileError": None,
            "results": results,
            "allPassed": all_passed,
        }
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
