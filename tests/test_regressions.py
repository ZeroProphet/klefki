import pytest
from klefki.algebra.concrete import (
    EllipticCurveGroupSecp256k1 as ECG,
    FiniteFieldCyclicSecp256k1 as CF,
    FiniteFieldSecp256k1 as F,
    JacobianGroupSecp256k1 as JG,
)
from klefki.algebra.utils import encode, decode
from klefki.algorithms import bits, lagrange_polynomial
from klefki.crypto.paillier import Paillier
from klefki.crypto.damgard_jurik import DJPaillier
from klefki.crypto.ssss import SSSS
from klefki.utils import to_keccak256int, to_u32s
from klefki.zkp.pedersen import PedersonCommitment, vertex_commitment, matrix_commitment


def test_negative_scalar_mult():
    G = ECG.G
    assert G @ (-1) == -G
    assert G @ (-5) + G @ 5 == ECG.identity()
    with pytest.raises(ValueError):
        list(bits(-1))


def test_jacobian_group_identity_and_inverse():
    J = JG(ECG.G)
    I = JG.identity()
    assert I + J == J
    assert J + I == J
    assert J + (-J) == I
    assert ECG(J.double()) == ECG.G + ECG.G


def test_algebra_encode_decode_roundtrip():
    pub = ECG.G @ CF(123456789)
    hex_str = encode(pub)
    assert len(hex_str) == 128
    assert decode(hex_str) == pub


def test_to_keccak256int_and_u32s():
    # Known Keccak-256("") = c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470
    assert to_keccak256int("") == int(
        "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470", 16
    )
    assert to_u32s(0) == [0]


def test_lagrange_polynomial():
    xs = [CF(1), CF(2), CF(3)]
    ys = [CF(2), CF(5), CF(10)]  # f(x) = x^2 + 1
    poly = lagrange_polynomial(xs, ys, field=CF)
    assert poly(CF(4)) == CF(17)


def test_paillier_and_dj_paillier():
    p, q = 61, 53
    paillier = Paillier(p, q)
    for m in (0, 1, 42, 1000):
        c = paillier.E(m)
        assert paillier.D(c).value == m

    dj = DJPaillier(p, q, s=2)
    c = dj.E(12345)
    assert dj.D(c).value == 12345


def test_pedersen_commitments():
    G = ECG.G
    H = ECG.G @ CF(7)
    x = CF(13)
    r = CF(29)
    pc = PedersonCommitment(G, H, x, r)
    pc.commit(CF(11), CF(17))
    pc.challenge(CF(5))
    assert pc.proof()

    vc = vertex_commitment([CF(2), CF(3)], CF(5), H, [G, G @ CF(2)])
    assert vc == (G @ CF(2) + (G @ CF(2)) @ CF(3)) + (H @ CF(5))
    mc = matrix_commitment([[CF(2)], [CF(3)]], CF(5), H, [G, G @ CF(2)])
    assert mc == vc


def test_ssss_threshold_exact():
    s = SSSS(CF)
    secret = CF(999999)
    s.setup(secret, k=3, n=5)
    shares = [s.join() for _ in range(3)]
    assert s.decrypt(shares[:2]) != secret
    assert s.decrypt(shares) == secret
