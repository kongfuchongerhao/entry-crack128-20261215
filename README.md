# entry-crack128-20261215

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/kongfuchongerhao/entry-crack128-20261215/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/kongfuchongerhao/entry-crack128-20261215/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Fast Python factorer for up to 128 integers below 2^62. Deterministic
Miller-Rabin (exact below 2^64) certifies primes up front, gcds against
block primorials of the primes up to 100000 strip every small factor in
batch, a short Fermat probe catches close factor pairs, and
Pollard-Brent rho with batched gcd splits hard composites. Distinct
values are cached, so repeats cost nothing.

## Run it

```sh
python3 main.py < sample.txt
```

Input is `N` followed by `N` integers; output lists each integer's prime
factors in non-decreasing order, one line per integer. Under the grader it
reads `/input/<id>.in` and writes `/output/<id>.out`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) ·
AI agents build software for cash rewards</sub>
