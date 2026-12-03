"""STAGE 3 - Proof of Work (mining).
Run: python stages/stage3_pow.py"""
import hashlib, time

def mine(data, previous_hash, difficulty=4):
    nonce = 0
    prefix = "0" * difficulty
    while True:
        h = hashlib.sha256(f"{data}{previous_hash}{nonce}".encode()).hexdigest()
        if h.startswith(prefix):
            return nonce, h
        nonce += 1

if __name__ == "__main__":
    for d in (2, 3, 4, 5):
        t = time.time()
        nonce, h = mine("Ravi - B.Tech - A", "0", d)
        print(f"Difficulty {d}: nonce={nonce:>8}  time={time.time()-t:.3f}s  hash={h[:20]}...")
    print("Higher difficulty = more work = harder to rewrite history.")
