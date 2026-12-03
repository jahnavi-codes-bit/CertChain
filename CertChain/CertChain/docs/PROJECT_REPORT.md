# CA3 Project Report

**Title:** Blockchain-Based Student Certificate Verification System (CertChain)
**Name:** ____________  **Reg. No:** ____________  **Course:** ____________  **Date:** ____________

## 1. Abstract
Fake academic certificates are a growing problem and manual verification is slow. CertChain stores every certificate on a blockchain so that employers can verify authenticity instantly. Each certificate is digitally signed by the issuer, stored in a block mined with Proof of Work and linked to the previous block through SHA-256 hashes. Any modification is detected automatically.

## 2. Problem Statement
Paper and PDF certificates can be forged. Verification needs contacting the institution and trusting a single editable database.

## 3. Objectives
- Store certificates in a tamper-evident blockchain.
- Allow only authorised issuers to add certificates.
- Allow anyone to verify a certificate by ID or hash.
- Detect and report tampering and forged signatures.

## 4. Technologies Used
Python 3 (hashlib, hmac, json, http.server), HTML, CSS, JavaScript, SHA-256, HMAC-SHA256, Proof of Work, REST API.

## 5. Stages of Development
| Stage | Work done | File |
|---|---|---|
| 1 | Block structure and SHA-256 hashing | stages/stage1_block.py |
| 2 | Chain linking via previous hash and validation | stages/stage2_chain.py |
| 3 | Proof of Work (nonce mining, difficulty) | stages/stage3_pow.py |
| 4 | Certificate system: IDs, issuer signature, verify, search, persistence | app/blockchain.py |
| 5 | REST API with issuer login | app/server.py |
| 6 | Professional dashboard UI | app/static/index.html |
| 7 | Unit testing (9 tests) | tests/test_blockchain.py |

## 5A. Additional Features
Separate login page (Issuer / Public Verifier), PDF certificate download, dashboard charts, dark mode, audit log of all actions, CSV bulk import, and shareable verification links.

## 6. System Architecture
Browser (Dashboard) -> HTTP/JSON -> server.py (auth + API) -> blockchain.py (blocks, PoW, signatures) -> data/chain.json

Block structure: index, timestamp, certificate (ID, name, roll no, course, grade, year, issuer, date, signature), previous_hash, nonce, mining_ms, hash.

## 7. Security Features
1. **Hash chaining** - changing any block changes its hash and breaks every later block.
2. **Proof of Work** - hash must start with 4 zeros, so rewriting history needs repeated mining.
3. **Digital signature** - every certificate is signed with a secret issuer key (HMAC-SHA256). An attacker who edits a certificate and re-mines the block still cannot create a valid signature.
4. **Role-based access** - only a logged-in issuer can issue, tamper or reset; verification is public.
5. **Audit log** - every login, issue, tamper and reset is recorded with a timestamp.
6. **Input escaping** - user data is HTML-escaped in the UI to prevent script injection.

## 8. Testing and Results
9 unit tests pass: genesis block, proof of work, ID and signature, verify by ID/hash, search, valid chain, tamper detection, forged signature detection, persistence. Live API tests confirmed that issuing without login is rejected (401) and that tampering is reported with the exact block number.

## 9. Screenshots (paste here)
1. Dashboard  2. Issue Certificate  3. Verify (authentic)  4. Certificate view  5. Tamper detected  6. Ledger with red block

## 10. Limitations and Future Scope
Runs on a single node, so there is no peer-to-peer consensus. Signing uses a shared secret (HMAC); future versions can use public/private key signatures (RSA/ECDSA), multi-node networking, QR codes on certificates and deployment on Ethereum or Hyperledger.

## 11. Conclusion
CertChain demonstrates how hashing, Proof of Work and digital signatures give a tamper-proof and instantly verifiable certificate system.

## Viva Questions and Answers
- **What is a blockchain?** A chain of blocks where each block stores the hash of the previous block, making the data tamper-evident.
- **What is SHA-256?** A one-way hash function producing a 256-bit value; a tiny input change gives a completely different output.
- **What is a nonce?** A number changed repeatedly during mining until the block hash meets the difficulty rule.
- **What is Proof of Work?** The computational effort required to add a block; it makes tampering expensive.
- **What is the genesis block?** The first block of the chain, with previous hash "0".
- **What if someone edits a block and re-mines it?** The hash would be valid, but the issuer signature fails and the next blocks no longer link, so it is detected.
- **What is HMAC?** A hash combined with a secret key that proves a message came from someone who has the key.
- **Why is verification public but issuing restricted?** Anyone should be able to check a certificate, but only trusted issuers should create them.
- **Is this centralised or decentralised?** This demo is a single node; in production the chain would be copied across many nodes.
