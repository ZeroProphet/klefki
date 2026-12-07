from klefki.algebra.concrete import (
    EllipticCurveGroupSecp256k1 as ECG,
    FiniteFieldCyclicSecp256k1 as CF,
    FiniteFieldSecp256k1 as F
)
from klefki.algebra.isomorphism import bijection
import secrets


def encode(key: ECG):
    x = f"{key.value[0].value:064x}"
    y = f"{key.value[1].value:064x}"
    return x + y


@bijection(encode)
def decode(key: str) -> ECG:
    x = F(int(key[:64], 16))
    y = F(int(key[64:], 16))
    return ECG((x, y))


def randfield(F):
    return F(secrets.randbelow(F.P))


def randgroup(G):
    return G(secrets.randbelow(G.N))
