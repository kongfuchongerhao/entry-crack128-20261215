#!/usr/bin/env python3
"""Factor up to 128 integers below 2**62, fast, in pure Python.

Strategy, per distinct value:
  * deterministic Miller-Rabin (exact below 2**64) certifies primes
    before any trial division, so prime inputs cost one test;
  * composites are stripped of small factors in batch: one gcd per
    block of 128 primes (all primes up to 100000, sieved at startup)
    against the block's primorial, the big operand reduced in C;
  * whatever survives has no factor <= 100000: a short Fermat probe
    catches close factor pairs, Pollard-Brent rho with batched gcd
    splits the rest.
Distinct values are memoised, so repeats in the input are free.
"""

import os
import sys
from math import gcd, isqrt, prod

SIEVE_LIMIT = 100000
BLOCK_SIZE = 128


def sieve_primes(limit):
    """All primes <= limit, odd-only sieve of Eratosthenes."""
    half = limit // 2
    alive = bytearray(b"\x01") * half
    alive[0] = 0
    for cand in range(3, isqrt(limit) + 1, 2):
        if alive[cand // 2]:
            first = cand * cand // 2
            alive[first:half:cand] = b"\x00" * ((half - 1 - first) // cand + 1)
    return [2] + [2 * i + 1 for i in range(1, half) if alive[i]]


PRIMES = sieve_primes(SIEVE_LIMIT)
BLOCKS = [PRIMES[i:i + BLOCK_SIZE] for i in range(0, len(PRIMES), BLOCK_SIZE)]
BLOCK_PRODUCTS = [prod(block) for block in BLOCKS]


def is_prime(n):
    """Deterministic Miller-Rabin; exact for every n < 2**64."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    if n % 3 == 0:
        return n == 3
    # Tiered witness sets, each exact below its bound; the final row
    # is the standard seven-base set covering all of 64 bits.
    if n < 1373653:
        witnesses = (2, 3)
    elif n < 25326001:
        witnesses = (2, 3, 5)
    elif n < 3215031751:
        witnesses = (2, 3, 5, 7)
    elif n < 2152302898747:
        witnesses = (2, 3, 5, 7, 11)
    elif n < 341550071728321:
        witnesses = (2, 3, 5, 7, 11, 13, 17)
    else:
        witnesses = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    odd_part = n - 1
    twos = (odd_part & -odd_part).bit_length() - 1
    odd_part >>= twos
    for base in witnesses:
        base %= n
        if base == 0:
            continue
        value = pow(base, odd_part, n)
        if value == 1 or value == n - 1:
            continue
        for _ in range(twos - 1):
            value = value * value % n
            if value == n - 1:
                break
        else:
            return False
    return True


def fermat_probe(n, steps=160):
    """A factor of n when its factor pair is close, else None."""
    root = isqrt(n)
    if root * root == n:
        return root
    a = root + 1
    gap = a * a - n
    for _ in range(steps):
        b = isqrt(gap)
        if b * b == gap:
            return a - b
        gap += 2 * a + 1
        a += 1
    return None


def pollard_brent(n):
    """One nontrivial factor of composite n, Brent's rho variant."""
    if n % 2 == 0:
        return 2
    shift = 1
    while True:
        y = shift + 1
        span = 1
        batch = 1
        divisor = 1
        anchor = saved = 0
        while divisor == 1 and span <= 1 << 22:
            anchor = y
            for _ in range(span):
                y = (y * y + shift) % n
            done = 0
            while done < span and divisor == 1:
                saved = y
                for _ in range(min(64, span - done)):
                    y = (y * y + shift) % n
                    batch = batch * (anchor - y) % n
                divisor = gcd(batch, n)
                done += 64
            span <<= 1
        if divisor == n:
            divisor = 1
            while divisor == 1:
                saved = (saved * saved + shift) % n
                divisor = gcd(anchor - saved, n)
        if 1 < divisor < n:
            return divisor
        shift += 1


_PRIME_MEMO = {}


def split_hard(n, out):
    """Factor n (no prime factor <= SIEVE_LIMIT) into out."""
    if n == 1:
        return
    # Cofactors recur across inputs; memoise the primality verdict so
    # a repeated hard cofactor never pays for Miller-Rabin twice.
    verdict = _PRIME_MEMO.get(n)
    if verdict is None:
        verdict = is_prime(n)
        _PRIME_MEMO[n] = verdict
    if verdict:
        out.append(n)
        return
    divisor = fermat_probe(n)
    if divisor is None or not 1 < divisor < n:
        divisor = pollard_brent(n)
    split_hard(divisor, out)
    split_hard(n // divisor, out)


_MEMO = {}


def factor(n):
    """Prime factors of n, non-decreasing, with multiplicity."""
    cached = _MEMO.get(n)
    if cached is not None:
        return cached
    if n < 2:
        result = () if n == 1 else (n,)
        _MEMO[n] = result
        return result
    if is_prime(n):
        result = (n,)
        _MEMO[n] = result
        return result
    found = []
    rest = n
    for block, block_product in zip(BLOCKS, BLOCK_PRODUCTS):
        if rest == 1:
            break
        # All primes below block[0] are already stripped, so a
        # remainder smaller than block[0]**2 must itself be prime.
        if rest < block[0] * block[0]:
            found.append(rest)
            rest = 1
            break
        common = gcd(rest, block_product)
        if common > 1:
            for prime in block:
                if common % prime == 0:
                    while rest % prime == 0:
                        found.append(prime)
                        rest //= prime
                    common //= prime
                    if common == 1:
                        break
    if rest > 1:
        split_hard(rest, found)
    found.sort()
    result = tuple(found)
    _MEMO[n] = result
    return result


def solve_text(data):
    """'N v1 ... vN' in, one space-separated factor line per value out."""
    numbers = list(map(int, data.split()))
    if not numbers:
        return ""
    count = min(numbers[0], len(numbers) - 1)
    lines = [" ".join(map(str, factor(v))) for v in numbers[1:1 + count]]
    return "\n".join(lines) + ("\n" if lines else "")


def main():
    payload = sys.stdin.buffer.read()
    if payload.strip():
        sys.stdout.write(solve_text(payload))
        return
    # Grader layout: read /input/<id>.in, write /output/<id>.out.
    if os.path.isdir("/input"):
        os.makedirs("/output", exist_ok=True)
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                with open(os.path.join("/input", name), "rb") as handle:
                    answer = solve_text(handle.read())
                target = os.path.join("/output", name[:-3] + ".out")
                with open(target, "w") as handle:
                    handle.write(answer)


if __name__ == "__main__":
    main()
