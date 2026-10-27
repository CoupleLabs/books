"""A constructed debugging exercise; no model or network access is required.

Run from books/:
  python3 ai-personal-growth/resources/pagination_debug_demo.py --implementation broken
  python3 ai-personal-growth/resources/pagination_debug_demo.py --implementation fixed

The broken implementation intentionally fails the same contract checks used for
its replacement. An exit status of 1 is expected for that demonstration.
"""

import argparse
import unittest


def validate(total, page_size):
    if type(total) is not int or total < 0:
        raise ValueError("total must be a non-negative integer")
    if type(page_size) is not int or page_size <= 0:
        raise ValueError("page_size must be a positive integer")


def broken_page_count(total, page_size):
    validate(total, page_size)
    return total // page_size + 1


def fixed_page_count(total, page_size):
    validate(total, page_size)
    full_pages, remainder = divmod(total, page_size)
    return full_pages + (1 if remainder else 0)


def contract_suite(page_count):
    class PaginationContract(unittest.TestCase):
        def test_empty(self):
            self.assertEqual(page_count(0, 10), 0)

        def test_one_item(self):
            self.assertEqual(page_count(1, 10), 1)

        def test_exact_page(self):
            self.assertEqual(page_count(10, 10), 1)

        def test_partial_second_page(self):
            self.assertEqual(page_count(11, 10), 2)

        def test_multiple_full_pages(self):
            self.assertEqual(page_count(20, 10), 2)

        def test_unit_page_size(self):
            self.assertEqual(page_count(3, 1), 3)

        def test_invalid_inputs(self):
            for total, page_size in (
                (-1, 10), (1, 0), (1, -1), (True, 10),
                (1, False), (1.5, 10), (1, 2.5),
            ):
                with self.subTest(total=total, page_size=page_size):
                    with self.assertRaises(ValueError):
                        page_count(total, page_size)

    return unittest.defaultTestLoader.loadTestsFromTestCase(PaginationContract)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implementation", choices=("broken", "fixed"), required=True)
    args = parser.parse_args()
    implementations = {"broken": broken_page_count, "fixed": fixed_page_count}
    result = unittest.TextTestRunner(verbosity=2).run(
        contract_suite(implementations[args.implementation])
    )
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
