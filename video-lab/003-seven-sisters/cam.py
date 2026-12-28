"""카메라: 사진과 같은 구도에서 시작해 언덕 끝을 넘어 절벽 쪽으로 난다"""
import math
NF=120
def cam(i):
    u=max(0.,(i-8)/(NF-8)); s=u*u*(1.7-.7*u); w=[math.sin(i*.11+k*2)*.05*u for k in range(3)]
    p=(24*s+w[0],138*s+w[1],45-3.5*s+4.0*math.sin(math.pi*s)**2+w[2]); a=math.radians(5.5*s); e=math.radians(-3.95+.9*s)
    return p,(p[0]+100*math.sin(a)*math.cos(e),p[1]+100*math.cos(a)*math.cos(e),p[2]+100*math.sin(e))
