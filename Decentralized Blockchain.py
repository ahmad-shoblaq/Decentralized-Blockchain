import hashlib, time

class Block:
    def __init__(self, i, ts, data, prev, nonce=0):
        self.index, self.ts, self.data, self.prev_hash, self.nonce = i, ts, data, prev, nonce
        self.hash = self.compute_hash()
    def compute_hash(self):
        return hashlib.sha256(f"{self.index}|{self.ts}|{self.data}|{self.prev_hash}|{self.nonce}".encode()).hexdigest()

class Blockchain:
    def __init__(self, difficulty=2):
        self.chain, self.difficulty = [], difficulty
        self.chain.append(Block(0, int(time.time()), "GENESIS", "0"))
    def valid_chain(self, ch):
        for i in range(1, len(ch)):
            a, b = ch[i-1], ch[i]
            if b.prev_hash != a.hash or b.hash != b.compute_hash() or not b.hash.startswith("0"*self.difficulty):
                return False
        return True
    def mine(self, b):
        t = "0"*self.difficulty
        while not b.hash.startswith(t):
            b.nonce += 1
            b.hash = b.compute_hash()
        return b.hash
    def setBlock(self, data):
        prev = self.chain[-1]
        b = Block(len(self.chain), int(time.time()), data, prev.hash)
        self.mine(b); self.chain.append(b); return b
    def getBlock(self, i): return vars(self.chain[i]) if 0 <= i < len(self.chain) else None
    def blocksExplorer(self):
        for b in self.chain: print(vars(b))

class Node:
    def __init__(self, name, difficulty=2):
        self.name, self.bc, self.peers = name, Blockchain(difficulty), set()
    def addPeer(self, other, mutual=True):
        self.peers.add(other); 
        if mutual: other.addPeer(self, False)
    def broadcastBlock(self, block):
        for p in self.peers: p.receiveBlock(block)
    def receiveBlock(self, b):
        last = self.bc.chain[-1]
        if b.index == last.index+1 and b.prev_hash == last.hash and b.hash == b.compute_hash() and b.hash.startswith("0"*self.bc.difficulty):
            self.bc.chain.append(b)
        else:
            self.resolveConflicts()
    def resolveConflicts(self):
        best = self.bc.chain
        for p in self.peers:
            if len(p.bc.chain) > len(best) and p.bc.valid_chain(p.bc.chain): best = p.bc.chain
        if best is not self.bc.chain and self.bc.valid_chain(best):
            self.bc.chain = [Block(x.index, x.ts, x.data, x.prev_hash, x.nonce) for x in best]
    def setBlock(self, data):
        b = self.bc.setBlock(data); self.broadcastBlock(b); return b
    def getBlock(self, i): return self.bc.getBlock(i)
    def blocksExplorer(self): self.bc.blocksExplorer()
