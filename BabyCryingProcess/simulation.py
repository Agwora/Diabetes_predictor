import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm, describe

np.random.seed(42)

def simulate_baby(start_time_in_sec=21*3600,max_cycles=50):
    C1,P1=7.0,10.0
    alpha,beta,gamma=0.3,15.0,0.4
    P_max,delta=120.0,1.0
    sigma_c,sigma_p=0.5,1.0
    
    C,P=[C1],[P1]
    i=1
    while i<=max_cycles:
        #next cry, modelled as an exponential model
        c_next=C1*np.exp(-alpha*i)+np.random.normal(0,sigma_c)
        c_next=max(delta,c_next)
        
        #next pause, modelled as a logistic model
        p_next=P1+beta*(1-np.exp(-gamma*i))+np.random.normal(0,sigma_p)
        p_next=min(P_max,max(0,p_next))
        
        C.append(c_next)
        P.append(p_next)
        
        if c_next<=delta:
            break
        i+=1
        
    #total time to sleep in seconds
    cycles=len(C)
    total_sec=sum(C[j]+P[j] for j in range(cycles-1))+C[-1]
    
    sleep_time_in_sec=start_time_in_sec+total_sec
    sleep_hour=(sleep_time_in_sec/3600)%24
    
    return {
        'cycles':cycles,
        'cry_duration':C,
        'pause_duration':P,
        'total_sec':total_sec,
        'sleep_time_24h':sleep_hour
        
    }
    
    #Monte carlo simulation
n_sims=1000
print("Simulating ...")
results=[simulate_baby() for _ in range(n_sims)]
print('done!')
sleep_times=[r['sleep_time_24h'] for r in results]

#Statistics summary
mean_sleep=np.mean(sleep_times)
std_sleep=np.std(sleep_times)
quatiles=np.percentile(sleep_times,[5,15,25,50,75,95])

print(f"Mean sleep_time: {mean_sleep:.2f} hours")
print(f"Std: {std_sleep:.2f} hours")
print(f"95% prediction interval: {quatiles[0]:.2f} - {quatiles[5]} hours")


#show one trajectory
single=simulate_baby()
cycles=range(len(single['cry_duration']))

plt.figure(figsize=(12,4))
plt.subplot(1,2,1)
plt.plot(cycles,single['cry_duration'], 'o-',label='Cry')
plt.plot(cycles,single['pause_duration'],'s-',label ='Pause')
plt.xlabel('Cycle')
plt.ylabel('Seconds')
plt.title('One Simulation trajectory')
plt.legend()
plt.grid(True)

plt.subplot(1,2,2)
plt.hist(sleep_times,bins=30,density=True,alpha=0.7)
plt.axvline(mean_sleep,color='r',linestyle='--',label='Mean')
plt.xlabel('Sleep time(hours)')
plt.ylabel('Density')
plt.title(f"Distribution of sleep onset(start 21:00)")

plt.legend()
plt.tight_layout()
plt.show()