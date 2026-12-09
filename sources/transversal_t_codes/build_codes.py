#!/usr/bin/env python3
"""Rebuild the transversal-T codes of Jain and Albert as factory circuits.

    .venv/bin/python sources/transversal_t_codes/build_codes.py          # write codes.json, factories.json
    .venv/bin/python sources/transversal_t_codes/build_codes.py --check  # rebuild, compare, write nothing

S. P. Jain and V. V. Albert, "Transversal Clifford and T-gate codes of short
length and high distance", IEEE J. Sel. Areas Inf. Theory 6, 127-137 (2025),
arXiv:2408.12752, construct one-qubit CSS codes admitting the logical ``T``
gate by DOUBLING (their Sec. III, after Betsumiya-Munemasa and Bravyi-Cross): a
self-dual CSS code ``[[n_sd,1,d_sd]]`` and a triorthogonal code
``[[n_tri,1,d_tri]]``, both with logical ``X`` on every qubit, give the
triorthogonal code ``[[2 n_sd + n_tri, 1, min(d_sd, d_tri + 2)]]`` whose
generator matrix is

    [ 1      1      1     ]     <- the logical row (every qubit)
    [ C_sd   C_sd   0     ]     <- the self-dual code's X stabilisers, twice
    [ 0      0      C_tri ]     <- the triorthogonal code's X stabilisers
    [ 0      1      1     ]

The paper prints parameters, not matrices.  This script builds every code it
can from the recipe and the classical codes the paper names, and writes each
one as a factory: wire 0 is the logical row (the output), wires ``1..`` the X
stabilisers (the checks), and column ``j`` -- physical qubit ``j`` -- is the
set of rows containing it, one ``pi/4`` rotation.  Transversal ``T`` on the code
is then exactly these rotations.

THE TWO FAMILIES
----------------
Table II ("weak triply even"): starting from ``[[1,1,1]]`` (one qubit), double
with the ``[[7,1,3]]`` Steane code, the doubly even ``[[17,1,5]]`` color code,
the ``[[23,1,7]]`` Golay code -- giving ``[[15,1,3]]``, ``[[49,1,5]]``,
``[[95,1,7]]`` -- then twice each with the doubly even quantum quadratic-residue
codes of length 47, 79, 103, 167, 191 and 199: ``[[189,1,9]]`` up to
``[[3239,1,31]]``.  A quantum QR code of prime length ``p = -1 mod 8`` comes from
the extended QR code ``[p+1, (p+1)/2]``, a doubly even self-dual code, by the
paper's puncture-and-dualise map (its Lemma 2.4): X and Z stabilisers are both
the even-weight QR subcode.  The paper's Theorem 3.1 makes every member weak
triply even, with a partition ``M+ | M-`` of the qubits such that ``T`` on
``M+`` and ``T-dagger`` on ``M-`` is the logical ``T^m``, ``m = 7``; this
script carries the partition through each doubling and the tests check it.

Table I ("triorthogonal"): the same chain to ``[[95,1,7]]``, then doubled with
the ``[[45,1,9]]`` code of a self-dual ``[46,23,10]`` code -- here the
"subtraction" of the ``[48,24,12]`` extended QR code (keep the words agreeing
on two coordinates, delete both; Gaborit's tables list the ``[46,23,10]`` as
``sub(XQ47)``) -- to ``[[185,1,9]]``, then with ``[[47,1,11]]`` to
``[[279,1,11]]``, then with a ``[[69,1,13]]`` code to ``[[417,1,13]]``, with
``[[79,1,15]]`` to ``[[575,1,15]]``, with the ``[[101,1,17]]`` code of the
self-dual ``[102,51,18]`` code ``sub(XQ103)`` to ``[[777,1,17]]``, with
``[[103,1,19]]`` to ``[[983,1,19]]``, and twice each with the quantum QR codes
of length 167, 191 and 199, up to ``[[3211,1,31]]``: all fifteen codes of the
table.

Gong's family ("G"): A. Gong, in a note in her repository
github.com/gongaa/RM127 (``triply-even/``, 2025), found two doubly even
self-dual CSS codes, ``[[41,1,9]]`` and ``[[65,1,13]]``, and doubled them with
the quantum QR codes of length 47 and 79 onto ``[[95,1,7]]``: ``[[177,1,9]]``,
``[[271,1,11]]``, ``[[401,1,13]]``, ``[[559,1,15]]``, each shorter than the
paper's code of the same distance.  Every input is doubly even, so every X
stabiliser weighs 0 mod 8 and ``T`` on every qubit is the logical ``T^m``,
``m = n mod 8`` (1 or 7): no S or CZ correction.  Her two self-dual codes are
in `gong_self_dual_codes.json`; the doubling is this script's.

Gong's chain continued ("GJ"): doubling her ``[[559,1,15]]`` with the
self-dual inputs Table I uses from distance 17 on -- ``[[101,1,17]]``,
``[[103,1,19]]`` and the quantum QR codes of length 167, 191 and 199, twice
each -- gives ``[[761,1,17]]`` up to ``[[3195,1,31]]``, each 16 qubits shorter
than the Table I code of the same distance.  These codes are built here, the
paper's method applied to her codes, and are credited to both.

The ``[[69,1,13]]`` code.  The paper takes it from a ``[70,35,14]`` code, but
the code it cites (Gulliver and Harada 1998) is only FORMALLY self-dual, and no
self-dual ``[70,35,14]`` code is known.  A ``[[69,1,13]]`` needs less: a
self-dual ``[70,35]`` code whose words through ONE coordinate all weigh at
least 14.  `search_sd70.py` searched every self-dual ``[70,35]`` code with an
automorphism of order 23 with three cycles and a fixed point, and exactly one
qualifies, at the fixed point: a ``[70,35,12]`` code, built here by `sd70` from
the three polynomials ``SD70_U``.  The tests prove its property by enumerating
all ``2^34`` of its words through that coordinate: the lightest weighs 14.

DISTANCES
---------
Every doubling's distance is ``min(d_sd, d_tri + 2)``, and in both chains it is
``d_tri + 2`` at every step; so the fault ``{j, n_sd + j} + (witness of the
triorthogonal input)``, two qubits of the self-dual blocks plus the input's
own witness, is a harmful fault of weight exactly the paper's ``d``.  Each
code's witness is built that way from ``{0}`` on ``[[1,1,1]]`` and checked
against the true syndromes before anything is written.  The lower bound is
the paper's theorem: ``d >= min(d_sd, d_tri + 2)`` with the self-dual input's
distance at least the classical distance less one.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODES_JSON = HERE / "codes.json"
FACTORIES_JSON = HERE / "factories.json"

PAPER = ("S. P. Jain and V. V. Albert, \"Transversal Clifford and T-gate codes "
         "of short length and high distance\", IEEE J. Sel. Areas Inf. Theory 6, "
         "127 (2025), arXiv:2408.12752")
CITE = "jain2025transversal"
#: The earliest publication of a code the paper rebuilds; the catalogue
#: credits a class to its earliest publication alone.  The 15- and 49-qubit
#: classes are already held (``15.1.3.a``, ``49.1.5.a``), so their records name
#: no citation and leave the held rows' credit as it is; the [[95,1,7]] class
#: is new and is credited to Sullivan.
HELD = (15, 49)
EARLIER = {
    15: ("bravyi2005universal", "the 15-qubit Reed-Muller code of Bravyi and "
                                "Kitaev (2005)"),
    49: ("bravyi2012magic", "the [[49,1,5]] code of Bravyi and Haah (2012)"),
    95: ("sullivan2024code", "the [[95,1,7]] code of Sullivan (2024), the "
                             "Golay code doubled onto [[49,1,5]]"),
}
GONG = ("A. Gong, \"On some K=1 codes admitting strongly transversal T\", "
        "note in github.com/gongaa/RM127, triply-even/ (2025)")
GONG_CITE = "gong2025triply"
GONG_JSON = HERE / "gong_self_dual_codes.json"
REGIME_G = "Gong doubling: triply even family"
REGIME_GJ = "Jain-Albert doubling of Gong's codes"
REGIME_II = "Jain-Albert doubling: weak triply even family"
REGIME_I = "Jain-Albert doubling: triorthogonal family"
STRENGTH = {
    REGIME_II: ("a code of the weak triply even family of Jain and Albert "
                "(arXiv:2408.12752, Table II; sources/transversal_t_codes/): "
                "quadratic-residue CSS codes doubled onto [[95,1,7]], rebuilt "
                "here from the paper's construction, where T on some qubits and "
                "T-dagger on the rest is a logical T; a verified witness, not a "
                "maximum"),
    REGIME_I: ("a code of the triorthogonal family of Jain and Albert "
               "(arXiv:2408.12752, Table I; sources/transversal_t_codes/), self-dual "
               "CSS codes doubled onto [[95,1,7]], rebuilt here from the "
               "paper's construction; a verified witness, not a maximum"),
    REGIME_G: ("a code of the triply even family of A. Gong (note in "
               "github.com/gongaa/RM127, triply-even/; sources/transversal_t_codes/): "
               "her doubly even self-dual [[41,1,9]] and [[65,1,13]] codes and "
               "quantum QR codes doubled onto [[95,1,7]], rebuilt here from her "
               "self-dual codes, where T on every qubit is a logical T or "
               "T-dagger; a verified witness, not a maximum"),
    REGIME_GJ: ("a code built here by the doubling method of Jain and Albert "
                "(arXiv:2408.12752) from the codes in A. Gong's repository "
                "(github.com/gongaa/RM127, triply-even/): her [[559,1,15]] "
                "doubled with the self-dual CSS codes of the paper's Table I "
                "from distance 17 on (sources/transversal_t_codes/); a verified "
                "witness, not a maximum"),
}

#: The self-dual [70,35,12] code behind Table I's [[69,1,13]] (`search_sd70.py`):
#: coordinates 0-22, 23-45, 46-68 are the three cycles of an automorphism of
#: order 23 and 69 is its fixed point.  It is spanned by cycle 1 plus the fixed
#: point, cycles 2 and 3 together, the 23 simultaneous cyclic shifts of
#: ``(u1, u2, u3)`` below -- three polynomials mod ``x^23 - 1`` in the ideal of
#: the even Golay subcode generated by ``(x + 1) g2`` -- and every vector of the
#: other such ideal, cubed, orthogonal to those shifts.  Every word through
#: coordinate 69 weighs at least 14, so puncturing there gives [[69,1,13]].
SD70_U = ([0, 5, 7, 10, 11, 14, 15, 17, 19, 20, 21, 22],
          [0, 2, 5, 8, 9, 10, 11, 12],
          [1, 2, 3, 5, 10, 12, 14, 17])
#: (x^23 - 1)/(x + 1) = g1 g2, the Golay generator polynomial and its reciprocal.
GOLAY_G1 = [11, 10, 6, 5, 4, 2, 0]

#: X stabilisers of the doubly even [[17,1,5]] code: one weight-8 and seven
#: weight-4 generators overlapping pairwise in 0 or 2 qubits.  The code is
#: unique up to qubit permutation -- with its parity bit appended it is the
#: self-dual [18,9,4] code d10+e7+f1, punctured at the f1 coordinate, the one
#: length-18 self-dual code with a coordinate no weight-4 word covers -- so
#: this is the 4.8.8 color code the paper uses (Bombin and Martin-Delgado).
COLOR17 = [
    [1, 2, 7, 8], [0, 4, 13, 16], [4, 9, 10, 13], [6, 7, 8, 14],
    [4, 9, 15, 16], [3, 5, 11, 12], [1, 2, 5, 12],
    [0, 1, 3, 6, 7, 12, 15, 16],
]


# ----------------------------------------------------------------- GF(2)
def weight(v: int) -> int:
    return v.bit_count()


def mask(support) -> int:
    out = 0
    for q in support:
        out |= 1 << q
    return out


def support(v: int) -> list[int]:
    out, q = [], 0
    while v:
        if v & 1:
            out.append(q)
        v >>= 1
        q += 1
    return out


def basis(vectors) -> list[int]:
    """A reduced row-echelon basis of the span, sorted by leading bit."""
    pivots: dict[int, int] = {}
    for v in vectors:
        for top in sorted(pivots, reverse=True):
            if (v >> top) & 1:
                v ^= pivots[top]
        if v:
            top = v.bit_length() - 1
            for other in pivots:
                if (pivots[other] >> top) & 1:
                    pivots[other] ^= v
            pivots[top] = v
    return [pivots[top] for top in sorted(pivots)]


def self_orthogonal(rows) -> bool:
    return all(weight(a & b) % 2 == 0 for i, a in enumerate(rows)
               for b in rows[i:])


def doubly_even(rows) -> bool:
    """Every word of the span has weight 0 mod 4: generators of weight 0 mod 4
    overlapping pairwise evenly."""
    return all(weight(r) % 4 == 0 for r in rows) and self_orthogonal(rows)


# --------------------------------------------------------- classical codes
def quadratic_residue_code(p: int) -> list[int]:
    """The binary QR code of prime length ``p = -1 mod 8``: the cyclic code
    spanned by the shifts of ``sum over residues r of x^r``, dimension
    ``(p + 1) / 2``."""
    if p % 8 != 7:
        raise ValueError(f"{p} is not -1 mod 8")
    residues = {(i * i) % p for i in range(1, p)}
    word = mask(residues)
    full = (1 << p) - 1
    shifts = [((word << s) | (word >> (p - s))) & full for s in range(p)]
    rows = basis(shifts)
    if len(rows) != (p + 1) // 2:
        raise AssertionError(f"QR({p}) came out of dimension {len(rows)}")
    return rows


def extend(rows, n: int) -> list[int]:
    """Append an overall parity bit at position ``n``."""
    return [r | ((weight(r) & 1) << n) for r in rows]


def subtract(rows, n: int, i: int, j: int) -> list[int]:
    """The words agreeing on coordinates ``i`` and ``j``, both deleted: a
    self-dual ``[n, n/2, d]`` code gives a self-dual ``[n-2, n/2-1, >= d-2]``."""
    agree = [r for r in rows if ((r >> i) ^ (r >> j)) & 1 == 0]
    differ = [r for r in rows if ((r >> i) ^ (r >> j)) & 1]
    agree += [differ[0] ^ r for r in differ[1:]]
    keep = [q for q in range(n) if q not in (i, j)]
    return basis([mask(t for t, q in enumerate(keep) if (r >> q) & 1)
                  for r in agree])


def is_self_dual(rows, n: int) -> bool:
    return len(basis(rows)) == n // 2 and self_orthogonal(rows)


def css_from_self_dual(rows, n: int) -> list[int]:
    """X stabilisers of the ``[[n-1, 1]]`` code of a self-dual ``[n, n/2]``
    code (the paper's Lemma 2.4): puncture the last coordinate to get ``C``;
    ``C-perp`` -- the words with a 0 there, shortened -- is both the X and the
    Z stabiliser space, and every qubit carries the logical X and Z."""
    if not is_self_dual(rows, n):
        raise AssertionError("the input is not self-dual")
    last = n - 1
    zero = [r for r in rows if not (r >> last) & 1]
    one = [r for r in rows if (r >> last) & 1]
    zero += [one[0] ^ r for r in one[1:]]
    out = basis([r & ((1 << last) - 1) for r in zero])
    if len(out) != n // 2 - 1:
        raise AssertionError("the shortened code has the wrong dimension")
    return out


def _mul23(a, b):
    """a * b in F2[x]/(x^23 - 1), polynomials as 23-bit ints."""
    out = 0
    while b:
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
        if a >> 23:
            a = (a & ((1 << 23) - 1)) | 1
    return out


def sd70() -> list[int]:
    """Generator rows of the self-dual [70,35,12] code `SD70_U` describes."""
    full = (1 << 23) - 1

    def place(polys):
        return sum(f << (23 * i) for i, f in enumerate(polys))

    def shift(v, k):
        return sum(_mul23((v >> (23 * i)) & full, 1 << k) << (23 * i)
                   for i in range(3))

    u = place(mask(f) for f in SD70_U)
    m1 = [shift(u, k) for k in range(23)]
    ideal2 = basis([_mul23(_mul23(mask(GOLAY_G1), 0b11), 1 << k) for k in range(23)])
    cube = [b << (23 * i) for i in range(3) for b in ideal2]
    # the vectors of ideal2^3 orthogonal to every shift of u: solve for the
    # combinations of `cube` with even overlap with each row of m1
    constraints = [mask(j for j, b in enumerate(cube) if weight(b & m) % 2)
                   for m in m1]
    lead = {r.bit_length() - 1: r for r in basis(constraints)}
    m2 = []
    for free in (j for j in range(len(cube)) if j not in lead):
        combo = 1 << free
        for top, r in lead.items():
            if (r >> free) & 1:
                combo |= 1 << top
        v = 0
        for j in support(combo):
            v ^= cube[j]
        m2.append(v)
    rows = [full | (1 << 69), (full << 23) | (full << 46)] + m1 + m2
    out = basis(rows)
    if not is_self_dual(out, 70):
        raise AssertionError("SD70_U does not give a self-dual [70,35] code")
    return out


# ------------------------------------------------------------------ codes
class Code:
    """A one-qubit triorthogonal code: ``rows[0]`` the logical row (every
    qubit), ``rows[1:]`` the X stabilisers, each a bitmask over ``n`` qubits."""

    def __init__(self, key, n, rows, d, witness, minus=None, m=None,
                 tables=(), recipe="", sd=None, tri=None, note=None):
        self.key, self.n, self.rows, self.d = key, n, rows, d
        self.witness = witness              # a harmful fault of weight d
        self.minus = minus                  # the M- of a TE* partition, or None
        self.m = m                          # |M+| - |M-| mod 8, or None
        self.tables, self.recipe = tuple(tables), recipe
        self.sd, self.tri = sd, tri
        self.note = note                    # a provenance remark, inherited

    @property
    def name(self):
        return f"[[{self.n},1,{self.d}]]"


SINGLE = Code("1", 1, [1], 1, [0], minus=[], m=1, recipe="one qubit")


def double(sd_stabs, n_sd, d_sd, tri: Code, sd_name, tables, de=False, note=None,
           triply_even=False):
    """The paper's doubling map (its Eq. 7).

    ``de`` says the self-dual input is doubly even with ``n_sd = m mod 8``;
    then Theorem 3.1 gives a weak triply even output, its partition built from
    the input's -- flipped first when needed so both sides have the same
    ``m``, since swapping ``M+`` and ``M-`` negates ``m``.

    ``triply_even`` says both inputs are triply even in the strong sense (every
    X stabiliser 0 mod 8, the self-dual one doubly even); then so is the output,
    and ``T`` on every qubit is the logical ``T^m``, ``m = n mod 8``: the
    partition with ``M-`` empty.  `check` confirms it.
    """
    n = 2 * n_sd + tri.n
    ones_sd = (1 << n_sd) - 1
    rows = [(1 << n) - 1]
    rows += [s | (s << n_sd) for s in sd_stabs]
    rows += [t << (2 * n_sd) for t in tri.rows[1:]]
    rows.append((ones_sd << n_sd) | (((1 << tri.n) - 1) << (2 * n_sd)))
    d = min(d_sd, tri.d + 2)
    if d != tri.d + 2:
        raise AssertionError("the witness below assumes d = d_tri + 2")
    witness = [0, n_sd] + [2 * n_sd + j for j in tri.witness]
    minus = m = None
    if de and tri.minus is not None:
        m_sd = n_sd % 8
        t_minus = set(tri.minus)
        if tri.m % 8 != m_sd:
            if (-tri.m) % 8 != m_sd:
                raise AssertionError("no orientation of the partition matches")
            t_minus = set(range(tri.n)) - t_minus       # flip: m -> -m
        # Theorem 3.1: M+ = M_de+ u (n_de + M_de+) u (2 n_de + M_te-),
        #              M- = M_de- u (n_de + M_de-) u (2 n_de + M_te+); M_de- = {}
        minus = sorted(2 * n_sd + j for j in range(tri.n) if j not in t_minus)
        m = (n - 2 * len(minus)) % 8
        if m != m_sd:
            raise AssertionError("Theorem 3.1 should keep m")
    if triply_even:
        minus, m = [], n % 8
    return Code(f"{n}", n, rows, d, witness, minus=minus, m=m, tables=tables,
                recipe=f"{sd_name} doubled onto {tri.name}", sd=sd_name,
                tri=tri.key, note=note or tri.note)


def gong_self_dual(n):
    """X stabilisers of Gong's doubly even self-dual ``[[n,1]]`` code, n = 41 or 65."""
    data = json.loads(GONG_JSON.read_text(encoding="utf-8"))
    rows = [mask(r) for r in data["codes"][str(n)]]
    if len(basis(rows)) != (n - 1) // 2 or not doubly_even(rows):
        raise AssertionError(f"Gong's [[{n},1]] code is not doubly even "
                             f"self-dual")
    return rows


def quantum_qr(p):
    """X stabilisers of the doubly even quantum QR code ``[[p, 1, .]]``."""
    xq = extend(quadratic_residue_code(p), p)
    if not doubly_even(xq):
        raise AssertionError(f"the extended QR code of length {p + 1} is not "
                             f"doubly even")
    return css_from_self_dual(xq, p + 1)


#: The minimum distance of each extended QR code used, as the paper's Table II
#: states it; the quantum QR code's distance is one less (its Lemma 2.4 and the
#: transitivity of the QR code's automorphism group).  The tests recompute the
#: values through p = 47 by enumerating every codeword.
QR_DISTANCE = {7: 4, 23: 8, 47: 12, 79: 16, 103: 20, 167: 24, 191: 28, 199: 32}


def build():
    """Every code this folder ships, as ``{key: Code}``, in build order."""
    codes = {}
    steane = quantum_qr(7)
    golay = quantum_qr(23)
    color = [mask(f) for f in COLOR17]
    if not doubly_even(color) or len(basis(color)) != 8:
        raise AssertionError("COLOR17 is not a doubly even [17,8] code")
    both = ("I", "II")
    c15 = double(steane, 7, 3, SINGLE, "[[7,1,3]] Steane code (QR 7)", both, de=True)
    c49 = double(color, 17, 5, c15, "[[17,1,5]] 4.8.8 color code", both, de=True)
    c95 = double(golay, 23, 7, c49, "[[23,1,7]] Golay code (QR 23)", both, de=True)
    for code in (c15, c49, c95):
        codes[code.key] = code
    # Table II: each quantum QR code twice
    tri = c95
    for p in (47, 79, 103, 167, 191, 199):
        stabs = quantum_qr(p)
        for _twice in range(2):
            tri = double(stabs, p, QR_DISTANCE[p] - 1, tri,
                         f"[[{p},1,{QR_DISTANCE[p] - 1}]] quantum QR code "
                         f"(extended QR [{p + 1},{(p + 1) // 2},{QR_DISTANCE[p]}])",
                         ("II",), de=True)
            codes[tri.key] = tri
    # Table I: the [46,23,10] subtraction code, then QR 47
    xq47 = extend(quadratic_residue_code(47), 47)
    sub46 = subtract(xq47, 48, 46, 47)
    c185 = double(css_from_self_dual(sub46, 46), 45, 9, c95,
                  "[[45,1,9]] code of the self-dual [46,23,10] code sub(XQ47)",
                  ("I",))
    c279 = double(quantum_qr(47), 47, 11, c185,
                  "[[47,1,11]] quantum QR code (extended QR [48,24,12])", ("I",))
    codes[c185.key] = c185
    codes[c279.key] = c279
    # ... and on, with the [[69,1,13]] code of the self-dual [70,35,12] SD70 and
    # the [[101,1,17]] code of the self-dual [102,51,18] sub(XQ103)
    xq103 = extend(quadratic_residue_code(103), 103)
    steps = [
        (css_from_self_dual(sd70(), 70), 69, 13,
         "[[69,1,13]] code of the self-dual [70,35,12] code SD70"),
        (quantum_qr(79), 79, 15, "[[79,1,15]] quantum QR code (extended QR [80,40,16])"),
        (css_from_self_dual(subtract(xq103, 104, 102, 103), 102), 101, 17,
         "[[101,1,17]] code of the self-dual [102,51,18] code sub(XQ103)"),
        (quantum_qr(103), 103, 19, "[[103,1,19]] quantum QR code (extended QR [104,52,20])"),
    ] + [(quantum_qr(p), p, QR_DISTANCE[p] - 1,
          f"[[{p},1,{QR_DISTANCE[p] - 1}]] quantum QR code "
          f"(extended QR [{p + 1},{(p + 1) // 2},{QR_DISTANCE[p]}])")
         for p in (167, 167, 191, 191, 199, 199)]
    tri = c279
    for stabs, n_sd, d_sd, name in steps:
        tri = double(stabs, n_sd, d_sd, tri, name, ("I",),
                     note=SD70_NOTE if n_sd == 69 else None)
        codes[tri.key] = tri
    # Gong's family: her [[41,1,9]] and [[65,1,13]] with QR 47 and QR 79
    tri = c95
    for stabs, n_sd, d_sd, name in [
            (gong_self_dual(41), 41, 9, "Gong's doubly even self-dual [[41,1,9]] code"),
            (quantum_qr(47), 47, 11, "[[47,1,11]] quantum QR code (extended QR [48,24,12])"),
            (gong_self_dual(65), 65, 13, "Gong's doubly even self-dual [[65,1,13]] code"),
            (quantum_qr(79), 79, 15, "[[79,1,15]] quantum QR code (extended QR [80,40,16])")]:
        tri = double(stabs, n_sd, d_sd, tri, name, ("G",), triply_even=True)
        codes[tri.key] = tri
    # ... continued with Table I's self-dual inputs from [[101,1,17]] on
    for stabs, n_sd, d_sd, name in steps[2:]:
        tri = double(stabs, n_sd, d_sd, tri, name, ("GJ",))
        codes[tri.key] = tri
    return codes


#: What every code doubled from the [[69,1,13]] owes to `search_sd70.py`.
SD70_NOTE = ("its [[69,1,13]] input is the self-dual [70,35,12] code found by "
             "sources/transversal_t_codes/search_sd70.py, whose words through the "
             "punctured coordinate all weigh at least 14, in place of the "
             "paper's [70,35,14] code, which is only formally self-dual")


# ------------------------------------------------------------- the checks
def triorthogonal(rows) -> bool:
    """Every pair and triple of rows overlaps evenly (the logical row too)."""
    for a, ra in enumerate(rows):
        for b in range(a + 1, len(rows)):
            pair = ra & rows[b]
            if not pair:
                continue
            if weight(pair) % 2:
                return False
            for c in range(b + 1, len(rows)):
                if weight(pair & rows[c]) % 2:
                    return False
    return True


def columns_of(code: Code) -> list[list[int]]:
    return [[q for q, r in enumerate(code.rows) if (r >> j) & 1]
            for j in range(code.n)]


def harmful(code: Code, fault) -> bool:
    """Zero syndrome on every check row and odd overlap with the logical row."""
    f = mask(fault)
    return (all(weight(r & f) % 2 == 0 for r in code.rows[1:])
            and weight(code.rows[0] & f) % 2 == 1)


def signed_phase_ok(code: Code) -> bool:
    """``T`` on ``M+``, ``T-dagger`` on ``M-`` is the logical ``T^m`` and does
    nothing on the stabilisers: in the factory picture, every degree-1, 2, 3
    coefficient of the signed phase vanishes on the check wires and the
    output's linear coefficient is ``m`` (the weight expansion of
    master_catalog/clifford.py, with signs)."""
    sign = [1] * code.n
    for j in code.minus:
        sign[j] = -1
    rows, N = code.rows, len(code.rows)

    def signed(v):
        return sum(sign[j] for j in support(v))

    if signed(rows[0]) % 8 != code.m % 8:
        return False
    for q in range(1, N):
        if signed(rows[q]) % 8:
            return False
    for q in range(N):
        for r in range(q + 1, N):
            pair = rows[q] & rows[r]
            if pair and (-2 * signed(pair)) % 8:
                return False
    # cubic coefficients are 4 x (signed triple overlap), odd overlaps are
    # excluded by triorthogonality, so they vanish already
    return True


def check(codes) -> None:
    for code in codes.values():
        where = code.name
        N = len(code.rows)
        if code.rows[0] != (1 << code.n) - 1:
            raise AssertionError(f"{where}: the logical row is not every qubit")
        if len(basis(code.rows)) != N:
            raise AssertionError(f"{where}: dependent rows")
        cols = columns_of(code)
        if len({tuple(c) for c in cols}) != code.n:
            raise AssertionError(f"{where}: repeated columns")
        if weight(code.rows[0]) % 2 == 0 or any(weight(r) % 2 for r in code.rows[1:]):
            raise AssertionError(f"{where}: row weights are not odd | even")
        if not triorthogonal(code.rows):
            raise AssertionError(f"{where}: not triorthogonal")
        if len(code.witness) != code.d or not harmful(code, code.witness):
            raise AssertionError(f"{where}: the witness is not a harmful fault "
                                 f"of weight {code.d}")
        if code.minus is not None and not signed_phase_ok(code):
            raise AssertionError(f"{where}: the M+/M- partition is not a "
                                 f"transversal T^{code.m}")


# ------------------------------------------------------------- the output
def certificate(code: Code) -> str:
    if code.tables == ("GJ",):
        return (f"built here by the doubling of Jain and Albert (arXiv:2408.12752) "
                f"from A. Gong's [[559,1,15]] (github.com/gongaa/RM127, "
                f"triply-even/): {code.recipe}; their doubling theorem (Sec. III) "
                f"gives d >= min(d_sd, d_tri + 2) = {code.d}, with d_sd at least "
                f"the classical distance less one (their Lemma 2.4) and the "
                f"distances of Gong's self-dual [[41,1,9]] and [[65,1,13]] codes "
                f"proved here by enumerating every word of their stabiliser spaces")
    if code.tables == ("G",):
        return (f"A. Gong (github.com/gongaa/RM127, triply-even/): {code.recipe}; "
                f"the doubling theorem (Jain and Albert, arXiv:2408.12752, Sec. "
                f"III) gives d >= min(d_sd, d_tri + 2) = {code.d}; the distances "
                f"of Gong's self-dual [[41,1,9]] and [[65,1,13]] codes are proved "
                f"here by enumerating every word of their stabiliser spaces")
    table = " and ".join(f"Table {t}" for t in code.tables)
    return (f"Jain and Albert (arXiv:2408.12752), {table}: {code.recipe}; the "
            f"doubling theorem of their Sec. III gives d >= min(d_sd, d_tri + 2) "
            f"= {code.d}, with d_sd at least the classical distance less one "
            f"(their Lemma 2.4)"
            + ("; the [[69,1,13]] input's distance is proved here by "
               "enumerating every word of SD70 through the punctured coordinate"
               if code.note else ""))


def records(codes):
    """``(codes.json payload, factories.json records)``."""
    meta, out = [], []
    for code in sorted(codes.values(), key=lambda c: (c.n, c.tables)):
        cols = columns_of(code)
        tables = list(code.tables)
        gong, both = tables == ["G"], tables == ["GJ"]
        regime = (REGIME_G if gong else REGIME_GJ if both
                  else REGIME_II if "II" in tables else REGIME_I)
        earlier = None if gong or both else EARLIER.get(code.n)
        prefix = "G" if gong else "GJ" if both else "JA"
        entry = {
            "id": f"{prefix}-{code.n}",
            "parameters": [code.n, 1, code.d],
            "tables": tables,
            "construction": code.recipe,
            "self_dual_input": code.sd,
            "triorthogonal_input": (f"G-{code.tri}" if (gong and code.tri != "95")
                                    or (both and code.tri == "559")
                                    else f"GJ-{code.tri}" if both
                                    else f"JA-{code.tri}" if code.tri not in (None, "1")
                                    else ("[[1,1,1]], one qubit" if code.tri else None)),
            "N": len(code.rows),
            "check_rows": len(code.rows) - 1,
            "witness": code.witness,
            "weak_triply_even": None if code.minus is None else
                                {"m": code.m, "minus": code.minus},
            "distance_certificate": certificate(code),
            "earlier_publication": earlier[1] if earlier else None,
            "note": code.note,
        }
        meta.append(entry)
        out.append({
            "k": 1, "N": len(code.rows), "n": code.n, "columns": cols,
            "gate": "T0", "d": code.d,
            "regime": regime, "strength": STRENGTH[regime],
            "discovery": "pre-existing",
            **({} if code.n in HELD else
               {"citations": [GONG_CITE] if gong else [CITE, GONG_CITE] if both
                             else [earlier[0]] if earlier else [CITE]}),
            "label": entry["id"],
            "file": "sources/transversal_t_codes/factories.json",
            "origin": GONG if gong else f"{PAPER}; {GONG}" if both else PAPER,
            "provenance": (f"{code.recipe} (Gong's note)" if gong else
                           f"{code.recipe}: the doubling method of Jain and Albert "
                           f"(arXiv:2408.12752) applied to the codes in A. Gong's "
                           f"repository (github.com/gongaa/RM127)" if both else
                           f"{code.recipe} ({' and '.join('Table ' + t for t in tables)})"),
            **({"notes": f"earlier publication: {earlier[1]}"} if earlier else
               {"notes": code.note} if code.note else {}),
        })
    return {"paper": PAPER, "gong": GONG, "codes": meta}, out


def render(payload) -> str:
    """``indent=1``, with integer lists kept on one line."""
    import re
    text = json.dumps(payload, indent=1)
    return re.sub(r"\[\s*\n\s*((?:-?\d+,\s+)*-?\d+)\s+\]",
                  lambda m: "[" + re.sub(r"\s+", " ", m.group(1)) + "]",
                  text) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="rebuild and compare with the committed files")
    args = parser.parse_args(argv)
    codes = build()
    check(codes)
    meta, out = records(codes)
    texts = {CODES_JSON: render(meta), FACTORIES_JSON: render(out)}
    for code in sorted(codes.values(), key=lambda c: c.n):
        print(f"  {code.name:<16} N = {len(code.rows):>3}  Table "
              f"{'/'.join(code.tables):<5} {code.recipe}")
    if args.check:
        stale = [path.name for path, text in texts.items()
                 if not path.exists() or path.read_text(encoding="utf-8") != text]
        if stale:
            raise SystemExit(f"out of date: {', '.join(stale)}")
        print("codes.json and factories.json are up to date")
        return 0
    for path, text in texts.items():
        path.write_text(text, encoding="utf-8")
    print(f"wrote {CODES_JSON.name} and {FACTORIES_JSON.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
