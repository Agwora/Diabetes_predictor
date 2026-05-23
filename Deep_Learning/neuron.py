import numpy as np

lst_h=[]
lst_h_=[]

x=5.0
target=1.0
learing_rate=0.5
w=0.0
for j in range(20):
    y=w*x 
    #predict y as close as possible
    #true y is 4

    #activation function
    h=1/(1+np.exp(-y))
    lst_h.append(h)
    
    #derivative of the activation function
    h_=h*(1-h)
    lst_h_.append(h_)
    
    print('done!')
    
    mse=(y-target)**2
    mse_diff=2*x*float(np.sum(y-target))
    print(mse)
    print(mse_diff)
    gradient=mse_diff*h_
    
    w=w-(learing_rate*gradient)
print(lst_h)
print(lst_h_)
print(w)
