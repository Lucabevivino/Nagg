import pandas as pd,numpy as np, pathlib as P
base=P.Path('/mnt/data'); runs={}; results=[]; cycles=[]
for i in range(2,6):
 r=f'R0{i}'; d=pd.read_csv(base/f'B05_{r}_ground_truth_aligned.csv'); g=pd.read_csv(base/f'B05_{r}_45deg_crossings.csv'); t=d[next(c for c in ['video_time_s','video_s_est','estimated_video_s'] if c in d)].to_numpy(); a=d.adc.to_numpy(); truth=(g[['physical_open_video_s','physical_close_video_s']].dropna().to_numpy() if i==2 else g[['open_s','close_s']].to_numpy() if i==5 else g.video_time_s.to_numpy()[:len(g)//2*2].reshape(-1,2)); y=np.any((t[:,None]>=truth[:,0])&(t[:,None]<truth[:,1]),axis=1); assert np.all(y==d.physical_open); runs[r]=(t,a,truth,y)
 for name,o,c,p in [('Fixed 435',435,435,1),('Fixed 420',420,420,1),('Fixed 430',430,430,1),('Hysteresis',425,435,2)]:
  state=False; count=0; z=[]
  for v in a:
   if not state:
    count=count+1 if v<o else 0
    if count>=p:state=True;count=0
   elif v>=c:state=False;count=0
   z.append(state)
  z=np.array(z); ix=np.where(np.diff(z.astype(int))!=0)[0]+1; pairs=t[ix].reshape(-1,2) if len(ix)%2==0 and not z[0] and not z[-1] else np.empty((0,2)); assert len(pairs)==len(truth),(r,name,len(pairs)); e=pairs-truth; de=e[:,1]-e[:,0]; assert abs(e).max()<1
  results.append(dict(run=r,algorithm=name,n=len(truth),samples=len(t),agreement=(y==z).mean()*100,mae=abs(de).mean()*1000,bias=de.mean()*1000,open=e[:,0].mean()*1000,close=e[:,1].mean()*1000,max=abs(de).max()*1000))
  for j,(gt,dt,err) in enumerate(zip(truth,pairs,de)):cycles.append(dict(run=r,algorithm=name,cycle=j+1,physical_open=gt[0],physical_close=gt[1],detected_open=dt[0],detected_close=dt[1],duration_error_ms=err*1000))
res=pd.DataFrame(results); print(res.round(2).to_string(index=False)); print('pooled');
for name,d in res.groupby('algorithm'):
 for group,x in [('dev',d.iloc[:3]),('all',d)]: print(name,group, np.average(x.mae,weights=x.n),np.average(x.bias,weights=x.n),np.average(x.agreement,weights=x.samples))
res.to_csv(base/'B08_final_metrics.csv',index=False); pd.DataFrame(cycles).to_csv(base/'B08_final_cycle_metrics.csv',index=False)
