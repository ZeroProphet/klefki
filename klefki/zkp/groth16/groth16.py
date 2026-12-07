from klefki.algebra.utils import randfield
from collections import namedtuple
from typing import Iterable, Tuple
from operator import add
from functools import reduce

RationalGenerator = namedtuple("RelationGenerator", [
                               "F", "G1", "G2", "Gt", "e", "g", "h", "l", "U", "V", "W", "T"])


def _nonzero_randfield(F):
    v = randfield(F)
    while v == F.zero():
        v = randfield(F)
    return v


def _poly_eval_in_group(coeffs, powers_g, identity):
    acc = identity
    for c, g_pow in zip(coeffs, powers_g):
        if c != 0:
            acc = acc + (g_pow @ c)
    return acc


def setup(R: RationalGenerator, m: int) -> Tuple[Iterable, Tuple]:
    tau = alpha, beta, delta, gamma, x = (
        _nonzero_randfield(R.F),
        _nonzero_randfield(R.F),
        _nonzero_randfield(R.F),
        _nonzero_randfield(R.F),
        _nonzero_randfield(R.F),
    )
    n = R.T.degree
    sigma_1 = [alpha, beta, delta] + \
              [x ** i for i in range(0, n)] + \
              [(R.U[i](x) * beta + R.V[i](x) * alpha + R.W[i](x)) / gamma for i in range(0, R.l)] + \
              [(R.U[i](x) * beta + R.V[i](x) * alpha + R.W[i](x)) / delta for i in range(R.l, m)] + \
              [(x ** i * R.T(x)) / delta for i in range(0, max(n - 1, 1))]
    sigma_2 = [beta, gamma, delta] + \
              [x ** i for i in range(0, n)]

    sigma = ([R.g @ s for s in sigma_1], [R.h @ s for s in sigma_2])
    return tau, sigma


def prov(R: RationalGenerator, H, tau, sigma, a) -> Tuple:
    r = randfield(R.F)
    s = randfield(R.F)
    sigma_1, sigma_2 = sigma
    n = R.T.degree
    m = len(a)

    alpha_1, beta_1, delta_1 = sigma_1[0], sigma_1[1], sigma_1[2]
    x_1 = sigma_1[3:3 + n]
    priv_ic = sigma_1[3 + n + R.l:3 + n + m]
    ht_1 = sigma_1[3 + n + m:]

    beta_2, _gamma_2, delta_2 = sigma_2[0], sigma_2[1], sigma_2[2]
    x_2 = sigma_2[3:3 + n]

    # Combine U_i and V_i polynomials with witness a before MSM in G1/G2
    u_coeffs = [R.F.zero()] * n
    v_coeffs = [R.F.zero()] * n
    for i in range(m):
        for j, c in enumerate(R.U[i].id):
            u_coeffs[j] = u_coeffs[j] + a[i] * c
        for j, c in enumerate(R.V[i].id):
            v_coeffs[j] = v_coeffs[j] + a[i] * c

    g1_zero = R.G1.identity()
    g2_zero = R.G2.identity()

    A_1 = alpha_1 + _poly_eval_in_group(u_coeffs, x_1, g1_zero) + (delta_1 @ r)
    B_1 = beta_1 + _poly_eval_in_group(v_coeffs, x_1, g1_zero) + (delta_1 @ s)
    B_2 = beta_2 + _poly_eval_in_group(v_coeffs, x_2, g2_zero) + (delta_2 @ s)

    C_priv = g1_zero
    for i in range(R.l, m):
        C_priv = C_priv + (priv_ic[i - R.l] @ a[i])

    H_poly = H.id if hasattr(H, "id") else H
    C_ht = _poly_eval_in_group(H_poly, ht_1, g1_zero)

    C_1 = C_priv + C_ht + (A_1 @ s) + (B_1 @ r) - (delta_1 @ (r * s))
    return (A_1, C_1, B_2)


def vfy(R, sigma_or_tau, a, pi):
    A_1, C_1, B_2 = pi
    lhs = R.e(A_1, B_2)
    if len(sigma_or_tau) == 2:
        sigma_1, sigma_2 = sigma_or_tau
        n = R.T.degree
        alpha_1 = sigma_1[0]
        beta_2, gamma_2, delta_2 = sigma_2[0], sigma_2[1], sigma_2[2]
        pub_ic = sigma_1[3 + n:3 + n + R.l]
        D = R.G1.identity()
        for i in range(R.l):
            D = D + (pub_ic[i] @ a[i])
        rhs = R.e(alpha_1, beta_2) * R.e(D, gamma_2) * R.e(C_1, delta_2)
        return lhs == rhs
    else:
        alpha, beta, delta, gamma, x = sigma_or_tau
        D = R.g @ (reduce(add, [
            a[i] * (beta * R.U[i](x) + alpha * R.V[i](x) + R.W[i](x))
            for i in range(0, R.l)]) / gamma)
        rhs = R.e(R.g @ alpha, R.h @ beta) * \
            R.e(D, R.h @ gamma) * \
            R.e(C_1, R.h @ delta)
        return lhs == rhs
