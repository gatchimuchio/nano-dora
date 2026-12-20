import random
import unittest
from collections import defaultdict
from math import log
from minidora.参照 import 参照記録
from nanodora.support import 文書参照供給器, _index_terms

def reference(provider,query,limit):
    scores=defaultdict(float)
    for token in sorted(set(_index_terms(query))):
        postings=provider.postings.get(token,())
        weight=log(1+(len(provider.records)-len(postings)+.5)/(len(postings)+.5))
        for i,tf in postings:
            norm=1.2*(.25+.75*provider.lengths[i]/provider.avg)
            scores[i]+=weight*tf*2.2/(tf+norm)
    return tuple(provider.records[i] for i in sorted(scores,key=lambda i:(-scores[i],i))[:limit])

class RetrievalRank(unittest.TestCase):
    def test_exact_rank_and_ties(self):
        rng=random.Random(293)
        terms=["alpha","betas","γ","東京","distribution","chemical","physics","rare","axis","period"]
        docs=[参照記録(str(i),"title "+terms[i%len(terms)]," ".join(rng.choices(terms,k=rng.randrange(2,70))),"source","test") for i in range(200)]
        docs.extend(参照記録(f"t{i}","tie","equal rare term","source","test") for i in range(8))
        provider=文書参照供給器(docs)
        queries=["tie equal","unknown","", "alpha alpha", "東京 γ"]+[" ".join(rng.choices(terms,k=rng.randrange(1,7))) for _ in range(40)]
        for query in queries:
            for limit in (-1,0,1,8,32,500):
                with self.subTest(query=query,limit=limit):
                    self.assertEqual(provider.検索(query,limit),reference(provider,query,limit))
        self.assertEqual(文書参照供給器(()).検索("alpha"),())
if __name__=="__main__":unittest.main()
