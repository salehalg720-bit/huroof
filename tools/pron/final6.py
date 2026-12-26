from cv6 import *
net=tr2([[r for r in K_ if not r[4]],A,S],[.5,.2,.3],800,11);torch.save({k:v.half() for k,v in net.state_dict().items()},'data/head6.pt')
