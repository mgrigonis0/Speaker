"""wd1: the fixed set of new lines (2026-12-22). Written for this test, never tuned on; for judging only. A line used for
tuning leaves the set. One syllable per note; notes as (semitones above the tonic, seconds)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
TUNE = [0, 2, 4, 5, 4, 2, 7, 5, 4, 2, 4, 0]
LINES = {
    'n1': 'my brother keeps a garden by the river',
    'n2': 'the winter train was seven minutes late',
    'n3': 'open up the window and let the morning in',
    'n4': 'nobody told me that the party was over',
    'n5': 'put your heavy jacket on the kitchen chair',
    'n6': 'we shared a bag of cherries on the beach',
    'n7': 'big dogs dig deep holes behind the barn',
    'n8': 'thank you for the letter you sent me',
}
TONIC = {'male': 50.0, 'female': 60.0}


def notes(text, sex, dur=0.38):
    sys.path.insert(0, PROTO); import lyrics as LY
    n = len(LY.default_notes(text))                      # one note per syllable the engine gives the text
    N = [(TONIC[sex] + TUNE[i % len(TUNE)], dur) for i in range(n)]
    N[-1] = (TONIC[sex], 2 * dur)
    return N
