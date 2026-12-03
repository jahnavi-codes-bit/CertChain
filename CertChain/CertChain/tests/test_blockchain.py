import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
from blockchain import Blockchain, DIFFICULTY


class TestCertChain(unittest.TestCase):
    def setUp(self):
        self.bc = Blockchain(os.path.join(tempfile.mkdtemp(), "chain.json"))

    def issue(self):
        return self.bc.issue_certificate("Ravi", "R1", "B.Tech", "A", "2026")

    def test_genesis_block(self):
        self.assertEqual(len(self.bc.chain), 1)
        self.assertEqual(self.bc.chain[0].previous_hash, "0")

    def test_proof_of_work(self):
        b = self.issue()
        self.assertTrue(b.hash.startswith("0" * DIFFICULTY))

    def test_certificate_id_and_signature(self):
        b = self.issue()
        self.assertTrue(b.certificate["certificate_id"].startswith("CC-2026-"))
        self.assertEqual(b.certificate["signature"], self.bc.sign(b.certificate))

    def test_verify_by_id_and_hash(self):
        b = self.issue()
        self.assertTrue(self.bc.verify(b.hash)["authentic"])
        self.assertTrue(self.bc.verify(b.certificate["certificate_id"])["authentic"])
        self.assertFalse(self.bc.verify("fake-id")["found"])

    def test_search(self):
        self.issue()
        self.assertEqual(len(self.bc.search("r1")), 1)
        self.assertEqual(len(self.bc.search("zzz")), 0)

    def test_valid_chain(self):
        self.issue()
        self.assertTrue(self.bc.validate()[0])

    def test_tamper_detected(self):
        b = self.issue()
        self.bc.tamper_demo()
        self.assertFalse(self.bc.validate()[0])
        self.assertFalse(self.bc.verify(b.hash)["authentic"])

    def test_forged_signature_detected(self):
        b = self.issue()
        b.certificate["grade"] = "A+"
        b.mine()   # attacker re-mines the block but cannot forge the signature
        ok, msg = self.bc.check_block(b.index)
        self.assertFalse(ok)
        self.assertIn("signature", msg)

    def test_persistence(self):
        self.issue()
        again = Blockchain(self.bc.path)
        self.assertEqual(len(again.chain), 2)
        self.assertTrue(again.validate()[0])


if __name__ == "__main__":
    unittest.main()
