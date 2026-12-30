class ApproxMixin:
    """Compare nested results; floats may differ in the last digits between Python versions."""

    def assert_same(self, expected, actual):
        if isinstance(expected, dict):
            self.assertEqual(set(expected), set(actual))
            for key in expected:
                self.assert_same(expected[key], actual[key])
        elif isinstance(expected, list):
            self.assertEqual(len(expected), len(actual))
            for a, b in zip(expected, actual):
                self.assert_same(a, b)
        elif isinstance(expected, float):
            self.assertAlmostEqual(expected, actual, places=9)
        else:
            self.assertEqual(expected, actual)
