import torch,time,numpy as np
from mhr import MHR
t=time.time();m=MHR.from_files(folder='assets',device=torch.device('cpu'),lod=1);print('load',time.time()-t)
