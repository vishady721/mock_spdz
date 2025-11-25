from .prime_field import PrimeFieldElement
from .spdz import SPDZShareMap
from .spdz import GLOBAL_MAC_KEY
from .spdz import MAC_KEY_SHARES
from .spdz import NUM_PARTIES

class BeaverTriple:
    def __init__(self, a, b, c):
        a_shares = SPDZShareMap.from_secret(a, GLOBAL_MAC_KEY, NUM_PARTIES, MAC_KEY_SHARES)
        b_shares = SPDZShareMap.from_secret(b, GLOBAL_MAC_KEY, NUM_PARTIES, MAC_KEY_SHARES)
        c_shares = SPDZShareMap.from_secret(c, GLOBAL_MAC_KEY, NUM_PARTIES, MAC_KEY_SHARES)
        self.a = a_shares
        self.b = b_shares
        self.c = c_shares
    
    def from_random():
        a = PrimeFieldElement.random()
        b = PrimeFieldElement.random()
        c = a * b
        return BeaverTriple(a, b, c)