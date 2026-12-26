"""Cross-check every sampled GLB key on the 37 full-travel airliner rigs."""
from check_legacy_exports import check,LENGTH,CLASSIC
import sys
JET_LENGTH=dict(b37m=35.56,b38m=39.47,b39m=42.11,b3xm=43.79,e175=31.68,e190e2=36.33,e195e2=41.60,
    a338=58.82,a339=63.66,a359=66.8,a35k=73.79,c919=38.90,b779=76.73,b77f=63.73,b763f=54.94,c909=33.46,b78x=68.30,
    g400=26.29,g500=27.79,g600=29.29,g700=33.48,g800=30.40,cl3500=20.90,cl650=20.86,
    global5500=29.50,global6500=30.30,global7500=33.80,global8000=33.80)
if __name__=='__main__':
    CLASSIC.update('dreamlifter a321 a319n a320n a321n a321xlr cs100 cs300 acj220'.split())
    JET_LENGTH.update(dreamlifter=71.68,a321=44.51,a319n=33.84,a320n=37.57,a321n=44.51,a321xlr=44.51,cs100=34.9758,cs300=38.6893,acj220=34.9758)
    LENGTH.update(JET_LENGTH)
    failures={}
    for k in sys.argv[1:] or JET_LENGTH:
        try:check(k)
        except (KeyError,AssertionError) as err:failures[k]=repr(err)
    assert not failures,failures
