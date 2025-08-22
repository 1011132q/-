import json
import sys
from jsonschema import validate, ValidationError

def run_validation(schema_path, test_cases_path):
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        with open(test_cases_path, 'r', encoding='utf-8') as f:
            test_cases = json.load(f)
    except FileNotFoundError as e:
        print(f"[ERROR] File not found: {e.filename}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON in file: {e}")
        sys.exit(1)

    print("--- Running Validation ---")
    success_count = 0
    total_cases = len(test_cases.get('test_cases', []))

    for i, case in enumerate(test_cases.get('test_cases', [])):
        case_id = case.get('case_id', f'unnamed_case_{i+1}')
        payload = case.get('payload')
        expected_error = case.get('expected_error')

        print(f"Running case: {case_id}...")

        if expected_error:
            try:
                validate(instance=payload, schema=schema)
                print(f"  [FAIL] Expected error but validation succeeded.")
            except ValidationError as e:
                if expected_error in e.message:
                    print(f"  [PASS] Successfully caught expected error: '{expected_error}'")
                    success_count += 1
                else:
                    print(f"  [FAIL] Unexpected validation error: {e.message}")
            except Exception as e:
                print(f"  [FAIL] An unexpected non-validation error occurred: {e}")
        else:
            try:
                validate(instance=payload, schema=schema)
                print("  [PASS] Validation succeeded.")
                success_count += 1
            except ValidationError as e:
                print(f"  [FAIL] Validation failed unexpectedly: {e.message}")
            except Exception as e:
                print(f"  [FAIL] An unexpected non-validation error occurred: {e}")

    print(f"--- Validation Complete: {success_count}/{total_cases} PASSED ---")
    if success_count != total_cases:
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python validate_schema.py <path_to_schema> <path_to_test_cases>")
        sys.exit(1)
    
    schema_file = sys.argv
    test_cases_file = sys.argv
    run_validation(schema_file, test_cases_file)