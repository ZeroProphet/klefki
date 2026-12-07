import base58
from klefki.algebra.concrete import FiniteFieldCyclicSecp256k1 as CF
from klefki.crypto.ecdsa.secp256k1 import pubkey, random_privkey
from klefki.bitcoin import gen_key_pair
from klefki.bitcoin.address import gen_address_from_priv
from klefki.bitcoin.public import decode_pubkey, gen_pub_key
from klefki.bitcoin.private import encode_privkey, decode_privkey


# Known Bitcoin mainnet compressed test vector for private key = 1
VEC_PRIV = CF(1)
VEC_WIF_COMPRESSED = "KwDiBf89QgGbjEhKnhXJuH7LrciVrZi3qYjgd9M7rFU73sVHnoWn"
VEC_PUB_COMPRESSED = (
    "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
)
VEC_ADDR_COMPRESSED = "1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH"


def test_known_vector():
    assert encode_privkey(VEC_PRIV) == VEC_WIF_COMPRESSED
    assert decode_privkey(VEC_WIF_COMPRESSED) == VEC_PRIV
    assert gen_pub_key(VEC_PRIV) == VEC_PUB_COMPRESSED
    assert gen_address_from_priv(VEC_PRIV) == VEC_ADDR_COMPRESSED


def test_priv_encode():
    key = random_privkey()
    encoded = encode_privkey(key)
    raw = base58.b58decode(encoded)
    assert len(raw) == 38  # 1 version + 32 key + 1 compressed flag + 4 checksum
    assert raw[0] == 0x80
    assert raw[33] == 0x01
    assert decode_privkey(encoded) == key


def test_key():
    for _ in range(5):
        priv, pub = gen_key_pair()
        assert decode_pubkey(pub) == pubkey(decode_privkey(priv))


def test_addr():
    for _ in range(2):
        key = random_privkey()
        addr = gen_address_from_priv(key)
        raw = base58.b58decode(addr)
        assert len(raw) == 25
        assert raw[0] == 0x00


def test_decode_pub():
    for _ in range(2):
        key = random_privkey()
        ans = pubkey(key)
        ret = decode_pubkey(gen_pub_key(key))
        assert ans == ret


def test_decode_priv():
    key = random_privkey()
    res = decode_privkey(encode_privkey(key))
    assert res == key
