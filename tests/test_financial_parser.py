import unittest
from io import StringIO
from unittest.mock import patch
import main

TEST_FILE_PREFIXES = ["amount_invalid", "amount_with_different_currencies", "amount_with_spaces", "date_invalid", "date_relaxed", "date_unformatted",
                      "merchant_category_unknown", "merchant_cluster_uber", "transactions_dirty"]


class TestMyFinancialParser(unittest.TestCase):
    def test_end_to_end(self):

        for file_prefix in TEST_FILE_PREFIXES:
            print("Running test for " + file_prefix)
            input_file = f"{file_prefix}.csv"
            output_file = f"{file_prefix}_report.txt"
            with patch('sys.stdout', new=StringIO()) as fake_stdout:

                main.main(f"test_results/testing_fixtures/{input_file}",
                          f"test_results/{output_file}")

                expected = read_file_as_string(
                    f"test_results/expected/{output_file}")
                result = read_file_as_string(f"test_results/{output_file}")

                self.assertEqual(
                    expected, result, msg=f"Failed on report match for {file_prefix}")


def read_file_as_string(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


if __name__ == '__main__':
    unittest.main()
