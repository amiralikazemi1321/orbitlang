OrbitLang random module
=======================

Install:
  Copy random.orbit into:
    orbit/modules/random.orbit

Run the test:
  orbit run tests/test_random.orbit

Public functions:
  seed(value)          Set the generator state for reproducible sequences.
  random()             Float in [0.0, 1.0).
  randint(a, b)        Integer in [a, b], inclusive.
  randrange(a, b)      Integer in [a, b), upper bound exclusive.
  uniform(a, b)        Float between a and b.
  choice(items)        Pick one item.
  shuffle(items)       Shuffle a list in place.
  choices(items, k)    Pick k items with replacement.
  sample(items, k)     Pick up to k items without replacement.
  getrandbits(k)       Return an integer assembled from k pseudo-random bits.
  getstate()           Return the current 32-bit state.
  setstate(value)      Restore/set the generator state.

Implementation:
  The 32-bit Linear Congruential Generator (LCG) is implemented in OrbitLang.
  The initial state is seeded using the runtime's time_ns() function.
  Calling seed(value) makes the sequence reproducible.

This generator is suitable for learning, games, and simple simulations, but
NOT for cryptography or security-sensitive tokens.

randrange currently supports the two-argument form: randrange(start, stop).
