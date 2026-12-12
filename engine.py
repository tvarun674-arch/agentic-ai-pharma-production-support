def investigate(logs):
    rules={"timeout":"Check upstream latency","permission denied":"Review access configuration","constraint failed":"Inspect data integrity"}
    return {"findings":[{"evidence":line,"recommendation":action} for line in logs for pattern,action in rules.items() if pattern in line.lower()],"requires_human_approval":True}

import unittest
class EngineTests(unittest.TestCase):
    def test_core(self):
        self.assertEqual(len(investigate(["API timeout"])["findings"]),1)
        self.assertTrue(investigate([])["requires_human_approval"])
if __name__ == '__main__':
    unittest.main()
