"""STAGE 1 - A single block and its SHA-256 hash.
Run: python stages/stage1_block.py"""
import hashlib, json, time

class Block:
    def __init__(self, index, data, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        content = json.dumps([self.index, self.timestamp, self.data, self.previous_hash], sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()

if __name__ == "__main__":
    b = Block(0, "Genesis Block", "0")
    print("Index        :", b.index)
    print("Data         :", b.data)
    print("Hash         :", b.hash)
    b.data = "Changed!"
    print("Hash after changing data:", b.calculate_hash())
    print("-> Hash changed, so any tampering is detectable.")
