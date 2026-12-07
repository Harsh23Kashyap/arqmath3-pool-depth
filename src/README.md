# src

The scoring code the sealed runner imports. Sealed in results/freeze.json; edit nothing here without a new seal.

- arqmath_eval.py: visual-id deduplication, the prime measures (nDCG′, MAP′, P′@10) through pytrec_eval-terrier, and nDCG0, which keeps unjudged formulae in place with gain 0. Reimplemented from the paper's description (section 5.5); no organizer code is copied.
- endpoint.py: the share of a run's nDCG′ that comes from dropping unjudged formulae, the team contrast D and its topic bootstrap.
- split.py: the fixed topic split (every fourth topic in sorted id order is development) and the seeded 25-topic evaluation cohort.

Run through scripts/run_extension.py or the tests; these modules have no command line of their own.
