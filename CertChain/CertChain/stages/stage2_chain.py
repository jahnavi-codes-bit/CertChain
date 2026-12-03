"""STAGE 2 - Linking blocks into a chain and validating it.
Run: python stages/stage2_chain.py"""
from stage1_block import Block

class Blockchain:
    def __init__(self):
        self.chain = [Block(0, "Genesis Block", "0")]

    def add_block(self, data):
        last = self.chain[-1]
        self.chain.append(Block(len(self.chain), data, last.hash))

    def is_valid(self):
        for i in range(1, len(self.chain)):
            cur, prev = self.chain[i], self.chain[i - 1]
            if cur.hash != cur.calculate_hash(): return False
            if cur.previous_hash != prev.hash: return False
        return True

if __name__ == "__main__":
    bc = Blockchain()
    bc.add_block("Ravi - B.Tech - A")
    bc.add_block("Anita - B.Tech - A+")
    print("Chain valid?", bc.is_valid())
    bc.chain[1].data = "Ravi - B.Tech - F"      # tamper
    print("After tampering, valid?", bc.is_valid())
