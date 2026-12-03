"""CertChain core: certificate blockchain with Proof of Work,
issuer digital signatures (HMAC-SHA256), certificate IDs and persistence."""
import hashlib, hmac, json, os, secrets, time, uuid
from datetime import date

DIFFICULTY = 4
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "chain.json")


class Block:
    def __init__(self, index, certificate, previous_hash, timestamp=None,
                 nonce=0, hash=None, mining_ms=0):
        self.index = index
        self.timestamp = timestamp or time.time()
        self.certificate = certificate
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.mining_ms = mining_ms
        self.hash = hash or self.calculate_hash()

    def calculate_hash(self):
        content = json.dumps([self.index, self.timestamp, self.certificate,
                              self.previous_hash, self.nonce], sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()

    def mine(self, difficulty=None):
        """Proof of Work: find a nonce so the hash starts with N zeros."""
        difficulty = difficulty or DIFFICULTY
        start = time.time()
        self.hash = self.calculate_hash()
        while not self.hash.startswith("0" * difficulty):
            self.nonce += 1
            self.hash = self.calculate_hash()
        self.mining_ms = round((time.time() - start) * 1000, 1)

    def to_dict(self):
        return self.__dict__.copy()


class Blockchain:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.key = self._load_key()
        self.chain = []
        if not self.load():
            genesis = Block(0, {"info": "Genesis Block"}, "0")
            genesis.mine()
            self.chain = [genesis]
            self.save()

    # ---------- security ----------
    def _load_key(self):
        key_path = os.path.join(os.path.dirname(self.path), "issuer.key")
        os.makedirs(os.path.dirname(key_path), exist_ok=True)
        if not os.path.exists(key_path):
            with open(key_path, "w") as f:
                f.write(secrets.token_hex(32))
        with open(key_path) as f:
            return f.read().strip().encode()

    def sign(self, cert):
        body = {k: v for k, v in cert.items() if k != "signature"}
        payload = json.dumps(body, sort_keys=True).encode()
        return hmac.new(self.key, payload, hashlib.sha256).hexdigest()

    def check_block(self, i):
        """Returns (ok, message) for a single block."""
        b = self.chain[i]
        if b.hash != b.calculate_hash():
            return False, "Block data was modified (hash mismatch)"
        if not b.hash.startswith("0" * DIFFICULTY):
            return False, "Proof of Work is invalid"
        if i > 0 and b.previous_hash != self.chain[i - 1].hash:
            return False, "Link to previous block is broken"
        if i > 0 and not hmac.compare_digest(b.certificate.get("signature", ""),
                                             self.sign(b.certificate)):
            return False, "Issuer signature is invalid"
        return True, "Block is authentic"

    # ---------- operations ----------
    def issue_certificate(self, name, roll_no, course, grade, year,
                          issuer="CertChain University"):
        cert = {"certificate_id": f"CC-{year}-{uuid.uuid4().hex[:8].upper()}",
                "name": name, "roll_no": roll_no, "course": course,
                "grade": grade, "year": year, "issuer": issuer,
                "issued_on": date.today().isoformat()}
        cert["signature"] = self.sign(cert)
        block = Block(len(self.chain), cert, self.chain[-1].hash)
        block.mine()
        self.chain.append(block)
        self.save()
        return block

    def find(self, query):
        q = query.strip()
        for b in self.chain[1:]:
            if q and (b.hash == q or b.certificate.get("certificate_id", "").upper() == q.upper()):
                return b
        return None

    def verify(self, query):
        b = self.find(query)
        if not b:
            return {"found": False}
        ok, msg = self.check_block(b.index)
        return {"found": True, "authentic": ok, "message": msg, "block": b.to_dict()}

    def search(self, text):
        t = text.strip().lower()
        return [b for b in self.chain[1:]
                if t and (t in b.certificate.get("roll_no", "").lower()
                          or t in b.certificate.get("name", "").lower())]

    def validate(self):
        for i in range(len(self.chain)):
            ok, msg = self.check_block(i)
            if not ok:
                return False, f"Block {i}: {msg}"
        return True, "Blockchain is valid. No tampering found."

    def stats(self):
        valid, msg = self.validate()
        times = [b.mining_ms for b in self.chain[1:] if b.mining_ms]
        by_course, by_year = {}, {}
        for blk in self.chain[1:]:
            c = blk.certificate
            by_course[c.get("course", "?")] = by_course.get(c.get("course", "?"), 0) + 1
            by_year[c.get("year", "?")] = by_year.get(c.get("year", "?"), 0) + 1
        return {"by_course": by_course, "by_year": dict(sorted(by_year.items())),
                "blocks": len(self.chain), "certificates": len(self.chain) - 1,
                "difficulty": DIFFICULTY, "valid": valid, "message": msg,
                "avg_mining_ms": round(sum(times) / len(times), 1) if times else 0,
                "latest_hash": self.chain[-1].hash}

    def tamper_demo(self):
        """Demo only: silently edit the grade of the latest certificate."""
        if len(self.chain) > 1:
            self.chain[-1].certificate["grade"] = "TAMPERED"
            self.save()

    def reset(self):
        if os.path.exists(self.path):
            os.remove(self.path)
        self.__init__(self.path)

    # ---------- storage ----------
    def save(self):
        with open(self.path, "w") as f:
            json.dump([b.to_dict() for b in self.chain], f, indent=2)

    def load(self):
        if not os.path.exists(self.path):
            return False
        try:
            with open(self.path) as f:
                self.chain = [Block(**d) for d in json.load(f)]
            return len(self.chain) > 0
        except Exception:
            return False
