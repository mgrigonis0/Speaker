"""lr8: d105_align with the aligner's weights from a local folder and its vocabulary read straight from vocab.json (the
repo's own tokenizer class wants espeak installed; only its symbol table is used). Import as AL, or run: ONLY_SUBSTRING"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
import d105_align as AL
W = os.environ.get('W2V_DIR', '/home/claude/data/m/w2v')
class _Tok:
    def get_vocab(self): return json.load(open(W + '/vocab.json'))
class _P: tokenizer = _Tok()
def _model():
    if AL._M is None:
        import torch; torch.set_num_threads(2)
        from transformers import Wav2Vec2ForCTC
        AL._M = (_P, Wav2Vec2ForCTC.from_pretrained(W).eval())
    return AL._M
AL.model = _model
if __name__ == '__main__':
    for t in AL.takes():
        if sys.argv[1] in t['id']: AL.run(t)
