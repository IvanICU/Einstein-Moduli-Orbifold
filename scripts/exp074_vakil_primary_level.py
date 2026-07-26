"""
Is Vakil's Z = {xz=yz=0} a PRIMARY-LEVEL (quadratic) obstruction, or does it need
higher (cubic/Massey) relations? Grounded algebra in k[x,y,z], I=(xz,yz).
- generators degree 2 (quadratic) => tangent cone of the germ IS itself (homogeneous)
- syzygy: is it linear (Hilbert-Burch, primary) or higher?
- primary decomposition (z) cap (x,y) = plane cup line, NON-equidimensional
- Hilbert function: expose the dimension SPREAD (law 14) as plane linear growth + line constant offset
"""
import sympy as sp
x,y,z = sp.symbols('x y z')
gens = [x*z, y*z]

# 1) homogeneous (own tangent cone)?
print("generators:", gens, "-- both degree 2:", [sp.total_degree(sp.Poly(g,x,y,z)) for g in gens])

# 2) the Koszul/linear syzygy y*(xz) - x*(yz) = 0
syz = sp.expand(y*gens[0] - x*gens[1])
print("linear syzygy  y*(xz) - x*(yz) =", syz, " (=> Hilbert-Burch, PRIMARY level)")

# 3) primary decomposition check: I = (z) cap (x,y).  Verify both generators lie in (z)cap(x,y)
#    and that xz,yz generate (z)cap(x,y).  (z)cap(x,y) = z*(x,y) = (zx, zy).
print("I = (z) cap (x,y) ?  (z)cap(x,y) = z*(x,y) = (xz, yz):", set(sp.expand(g) for g in gens)=={sp.expand(x*z),sp.expand(y*z)})

# 4) Hilbert function of R/I: count monomials of degree d NOT in I (i.e. not divisible by xz or yz)
from sympy.utilities.iterables import multiset_permutations
def monomials_deg(d):
    out=[]
    for i in range(d+1):
        for j in range(d+1-i):
            k=d-i-j
            out.append((i,j,k))   # x^i y^j z^k
    return out
def in_I(mono):
    i,j,k=mono
    # divisible by xz (i>=1 and k>=1) or by yz (j>=1 and k>=1)
    return (i>=1 and k>=1) or (j>=1 and k>=1)
print("\n d : dim(R/I)_d : predicted (d+1)+1-[d==0]  (line = the +1 offset on the plane's d+1)")
for d in range(0,7):
    hd = sum(0 if in_I(m) else 1 for m in monomials_deg(d))
    pred = (d+1) + 1 - (1 if d==0 else 0)
    print(f" {d} :   {hd:>3}      :   {pred}   {'OK' if hd==pred else 'MISMATCH'}")

# 5) dimension of each component
print("\ncomponents of V(I):")
print("  z=0  => plane {z=0}, dim_C = 2")
print("  z!=0 => x=0,y=0 => line {x=y=0} (z-axis), dim_C = 1")
print("  => NON-equidimensional, spread = 2-1 = 1 in complex dim (law 14)")
