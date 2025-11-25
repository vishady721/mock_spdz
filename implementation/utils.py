from .prime_field import PrimeFieldElement

def distribute_shares(secret, num_parties):
    shares = []
    for _ in range(num_parties - 1):
        share = PrimeFieldElement.random()
        shares.append(share)
        secret -= share
    shares.append(secret)
    return shares