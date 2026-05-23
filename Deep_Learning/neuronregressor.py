#1 set up
x=[2,4]
y=4
w=[]
lr=0.1
starting_weight=0.5
print(f"Strating weight: {starting_weight}")

#2 The training loop

for step in range(20):
    for i in x:
        #forward pass
        prediction=i*starting_weight
        
        #we calculate the error
        error=(prediction-y)**2
        
        #backpropagation: finding the direction to turn
        #the derivative of (x*w-y)**2 with respect to w
        gradient=2*i*(prediction-y)
        
        #nudge the weight to the opposite direction of the error
        starting_weight=starting_weight-(lr*gradient)
        print(f"step {step+1}: pred: {prediction:.4f},error= {error:.4f},new weight= {starting_weight:.4f}")
    
print(f"Final results: {x[0]}*{starting_weight:.2f}={x[0]*starting_weight:.2f}")
print(f"Final results: {x[1]}*{starting_weight:.2f}={x[1]*starting_weight:.2f}")
