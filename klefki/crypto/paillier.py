from math import gcd
import secrets
from klefki.algebra.utils import randfield
from klefki.algebra.meta import field
from klefki.numbers import lcm


def L(x, n):
    return (x - 1) // n


class Paillier():

    def __init__(self, P, Q):
        assert gcd(P * Q, (P - 1) * (Q - 1)) == 1

        N = P * Q
        Lam = lcm(P - 1, Q - 1)

        F = field(N)
        DF = field(N**2)
        while True:
            G = randfield(DF)
            if G.value == 0 or gcd(G.value, N**2) != 1:
                continue
            l_val = L(pow(G.value, Lam, N**2), N)
            if gcd(l_val, N) == 1:
                break

        self.N = N
        self.G = G
        self.privkey = Lam
        self.pubkey = (self.N, self.G)

    @classmethod
    def encrypt(cls, m, pub):
        N, G = pub

        if hasattr(m, "value"):
            m = m.value

        while True:
            r_int = secrets.randbelow(N - 1) + 1
            if gcd(r_int, N) == 1:
                break
        r = G.type(r_int)
        return G**m * r**N

    @classmethod
    def decrypt(cls, c, priv, pub):
        Lam = priv
        N, G = pub

        F = field(N, "N")
        return F(L((c ** Lam).value, N)) * ~F(L(pow(G, Lam).value, N))

    def E(self, m, pub=None):
        return self.encrypt(m, pub or self.pubkey)

    def D(self, c, priv=None, pub=None):
        return self.decrypt(c, priv or self.privkey, pub or self.pubkey)

    def test(self):
        m = secrets.randbelow(self.N)
        assert m == self.D(self.E(m)).value
        return self
