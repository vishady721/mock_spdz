from .prime_field import PrimeFieldElement
from .utils import distribute_shares
import random
import copy

GLOBAL_MAC_KEY = PrimeFieldElement.random()
NUM_PARTIES = 3

class MACKeyShares:
    def __init__(self, mac_key, num_parties):
        key_share_map = {}
        mac_key_shares = distribute_shares(mac_key, num_parties)
        for (party, mac_key_share) in zip(range(1, num_parties + 1), mac_key_shares):
            key_share_map[party] = mac_key_share
        self.key_share_map = key_share_map
    
    def __get__(self, party):
        return self.key_share_map[party]
    
    def __set__(self, party, value):
        self.key_share_map[party] = value

MAC_KEY_SHARES = MACKeyShares(GLOBAL_MAC_KEY, NUM_PARTIES)

class SPDZShare:
    def __init__(self, secret_share, mac_share):
        self.secret_share = secret_share
        self.mac_share = mac_share

    def __add__(self, other, party = None, mac_key_shares = None, designated_party = False):
        if type(other) == SPDZShare:
            new_secret_share = self.secret_share + other.secret_share
            new_mac_share = self.mac_share + other.mac_share
            return SPDZShare(new_secret_share, new_mac_share)
        if type(other) == PrimeFieldElement:
            new_secret_share = self.secret_share
            if designated_party:
                new_secret_share += other
            new_mac_share = self.mac_share + (mac_key_shares[party] * other)
            return SPDZShare(new_secret_share, new_mac_share)
        
    def __mul__(self, other):
        assert(type(other) == PrimeFieldElement)
        new_secret_share = self.secret_share * other
        new_mac_share = self.mac_share * other
        return SPDZShare(new_secret_share, new_mac_share)
    
    def __neg__(self):
        return self * PrimeFieldElement(-1)
    
    def __sub__(self, other):
        return self + (-other)

class SPDZShareMap:
    def __init__(self, share_map, num_parties, mac_key_shares):
        self.num_parties = num_parties
        self.share_map = share_map
        self.mac_key_shares = mac_key_shares
    
    def from_secret(secret, global_mac_key, num_parties, mac_key_shares):
        spdz_share_map = {}
        global_mac_key = PrimeFieldElement.random()
        mac = secret * global_mac_key
        mac_shares = distribute_shares(mac, num_parties)
        secret_shares = distribute_shares(secret, num_parties)
        for (party_idx, (secret_share, mac_share)) in enumerate(zip(secret_shares, mac_shares)):
            spdz_share_map[party_idx + 1] = SPDZShare(secret_share, mac_share)
        return SPDZShareMap(spdz_share_map, num_parties, mac_key_shares)
    
    def partial_open(self):
        designated_party = random.randint(1, self.num_parties)
        designated_party_data_share = self.share_map[designated_party].secret_share
        # Where every other party communicates their share to the designated party
        for party in self.share_map:
            if party != designated_party:
                designated_party_data_share += self.share_map[party].secret_share
        return designated_party_data_share

    def __add__(self, other):
        share_map = copy.deepcopy(self.share_map)
        if type(other) == PrimeFieldElement:
            designated_party = random.randint(1, self.num_parties)
            for party in share_map:
                share_map[party] = share_map[party].add(other, party, designated_party, self.mac_key_shares)
            return SPDZShareMap(share_map)
        if type(other) == SPDZShareMap:
            for party in share_map:
                share_map[party] += other.share_map[party]
            return SPDZShareMap(share_map)
    
    def __mul__(self, other):
        share_map = copy.deepcopy(self.share_map)
        if type(other) == PrimeFieldElement:
            for party in share_map:
                share_map[party] *= other
            return SPDZShareMap(share_map)
        if type(other) == SPDZShareMap:
            return SPDZShareMap(share_map)