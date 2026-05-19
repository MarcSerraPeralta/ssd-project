# Save this as script.py and run it using: python script.py
from sage.all import *

# Now you can use SageMath specific functions and objects
x = var('x')
f = sin(x)**2 + cos(x)**2

print("Simplified expression:", f.simplify_full())
print("Integral of x^2:", integrate(x**2, x))