
import parser
import random
import string
import tempfile
import json
import io
import copy

from pathlib import Path
from contextlib import redirect_stdout
from collections import Counter

random.seed(42)

TESTS_PER_METHOD = 100
bugs = []
results = Counter()
total = 0


def random_text():
    return "".join(
        random.choices(
            string.ascii_letters + string.digits,
            k=random.randint(1, 30)
        )
    )


def run_test(name, function, args, oracle=None, expected=()):
    global total
    total += 1
    results[name] += 1
    original_input = repr(args)

    try:
        with redirect_stdout(io.StringIO()):
            result = function(*args)

        if oracle is not None and not oracle(result):
            raise AssertionError("Unexpected result")

    except Exception as error:
        if isinstance(error, expected):
            return

        bugs.append({
            "method": name,
            "test": total,
            "input": original_input,
            "error_type": type(error).__name__,
            "error": str(error)
        })


with tempfile.TemporaryDirectory() as directory:

    for i in range(TESTS_PER_METHOD):

        text = random_text()
        value = random.randint(-10000, 10000)

        data = {
            "first": {"nested": value},
            "second": {"target": text}
        }

        samples = [
            f"apiVersion: v1\nkind: ConfigMap\nname: {text}\n",
            f"name: {text}\nnumber: {value}\n",
            "",
            "broken: [1, 2",
            "null",
            "[]",
            "{}",
            f"items:\n  - {text}\n  - {value}\n",
            f"name: {text}\n---\nname: second\n",
            f"1.5: {text}\n"
        ]

        content = samples[i % len(samples)]

        path = Path(directory) / f"test_{i}.yaml"
        path.write_text(content, encoding="utf-8")

        filename = str(path)
        parser.key_jsonpath_mapping.clear()

        # 1. Check unusual YAML paths
        run_test(
            "checkIfWeirdYAML",
            parser.checkIfWeirdYAML,
            (text + ".yaml",),
            lambda r: isinstance(r, bool)
        )

        # 2. Find the hierarchy of a value
        run_test(
            "keyMiner",
            parser.keyMiner,
            (copy.deepcopy(data), text),
            lambda r: r == ["second", "target", text]
        )

        # 3. Recursively collect dictionary keys
        keys = []

        run_test(
            "getKeyRecursively",
            parser.getKeyRecursively,
            (copy.deepcopy(data), keys),
            lambda r: dict(keys) == {
                "first": 0,
                "nested": 1,
                "second": 0,
                "target": 1
            }
        )

        # 4. Recursively collect dictionary values
        run_test(
            "getValuesRecursively",
            lambda d: list(parser.getValuesRecursively(d)),
            (copy.deepcopy(data),),
            lambda r: r == [value, text]
        )

        # 5. Validate Kubernetes YAML
        run_test(
            "checkIfValidK8SYaml",
            parser.checkIfValidK8SYaml,
            (filename,),
            lambda r: isinstance(r, bool)
        )

        # 6. Find values associated with a key
        values = []

        run_test(
            "getValsFromKey",
            parser.getValsFromKey,
            (copy.deepcopy(data), "target", values),
            lambda r: values == [text]
        )

        # 7. Validate Helm paths
        run_test(
            "checkIfValidHelm",
            parser.checkIfValidHelm,
            (f"helm/{text}/values.yaml",),
            lambda r: isinstance(r, bool)
        )

        # 8. Read YAML as a string
        run_test(
            "readYAMLAsStr",
            parser.readYAMLAsStr,
            (filename,),
            lambda r: r == content
        )

        # 9. Check YAML parsing errors
        run_test(
            "checkParseError",
            parser.checkParseError,
            (filename,),
            lambda r: r == (i % len(samples) != 3)
        )

        # 10. Load multiple YAML documents
        parser.key_jsonpath_mapping.clear()

        run_test(
            "loadMultiYAML",
            parser.loadMultiYAML,
            (filename,),
            lambda r: isinstance(r, list)
        )


report = {
    "random_seed": 42,
    "methods_tested": len(results),
    "total_tests": total,
    "passed": total - len(bugs),
    "bug_occurrences": len(bugs),
    "tests_per_method": dict(results),
    "bugs": bugs
}

with open("fuzz_results.json", "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("=" * 55)
print("AUTOMATED FUZZ TESTING COMPLETE")
print("=" * 55)

for method, count in results.items():
    print(f"{method}: {count} tests")

print("-" * 55)
print(f"Methods tested: {len(results)}")
print(f"Total tests: {total}")
print(f"Passed: {total - len(bugs)}")
print(f"Potential bug occurrences: {len(bugs)}")

print("\nFindings by method and error type:")

summary = Counter(
    (bug["method"], bug["error_type"])
    for bug in bugs
)

for (method, error), count in summary.items():
    print(f"{method}: {error} ({count})")

print("\nResults saved to fuzz_results.json")
