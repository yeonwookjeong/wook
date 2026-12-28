"""영상 프레임 -> 물리 시각. 충돌 순간만 약 4배 느리게."""
import numpy as np
NF_=100
_t=np.arange(NF_+1)/24
_r=np.interp(_t,[0,.50,.58,1.35,1.9,2.6,5],[1,1,.24,.24,1,1.25,1.25]); _s=np.concatenate([[0.03],0.03+np.cumsum(_r)/24])
def simt(i): return float(min(_s[i],3.8))
def rate(i): return float(_r[i])
if __name__=='__main__': print([round(simt(i),2) for i in range(0,NF_,6)],simt(NF_-1))
