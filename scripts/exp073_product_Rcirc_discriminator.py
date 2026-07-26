"""
GROUND the correction (door 2): on a product of two hyperbolic planes HxH (KE, E=-1),
verify the DISCRIMINATOR in the agent's argument -- the curvature action Rcirc(h)_{ij}
= R_{ikjl} h^{kl} in the Lichnerowicz Laplacian:
  DIAGONAL  h = Re(dz1^2)   = dx1^2 - dy1^2      (a quadratic differential on factor 1)
  MIXED     h = Re(dz1 dz2) = dx1 dx2 - dy1 dy2  (holomorphic Sym^2 Omega^1, mixed)
Claim: Rcirc(h_diag) is nonzero & proportional to h_diag (=> genuine Einstein deformation),
       Rcirc(h_mixed) = 0 (=> Delta_L h_mixed = nabla*nabla h_mixed + 2E h = -2E h + 2E h = 0 != 2E h,
                             so mixed holomorphic section is NOT an Einstein deformation).
Both nabla*nabla h = -2E h (holomorphic, same Bochner) => Rcirc is the whole discriminator.
"""
import sympy as sp

x1,y1,x2,y2 = sp.symbols('x1 y1 x2 y2', real=True)
X = [x1,y1,x2,y2]
n = 4
# product Poincare metric: g1=(dx1^2+dy1^2)/y1^2, g2=(dx2^2+dy2^2)/y2^2
g = sp.zeros(n,n)
g[0,0]=1/y1**2; g[1,1]=1/y1**2; g[2,2]=1/y2**2; g[3,3]=1/y2**2
gi = g.inv()

def d(f,i): return sp.diff(f, X[i])

# Christoffel Gamma^a_{bc}
Gam = [[[sp.simplify(sum(gi[a,e]*(d(g[e,b],c)+d(g[e,c],b)-d(g[b,c],e)) for e in range(n))/2)
         for c in range(n)] for b in range(n)] for a in range(n)]

# Riemann R^a_{bcd} = d_c Gam^a_{db} - d_d Gam^a_{cb} + Gam^a_{ce}Gam^e_{db} - Gam^a_{de}Gam^e_{cb}
def Rup(a,b,c,dd):
    t = d(Gam[a][dd][b], c) - d(Gam[a][c][b], dd)
    t += sum(Gam[a][c][e]*Gam[e][dd][b] - Gam[a][dd][e]*Gam[e][c][b] for e in range(n))
    return sp.simplify(t)
# lower: R_{abcd}=g_{ae}R^e_{bcd}
def Rlow(a,b,c,dd):
    return sp.simplify(sum(g[a,e]*Rup(e,b,c,dd) for e in range(n)))

# sanity: sectional curvature of factor 1 plane. R_{0101}/(g00 g11 - g01^2) should be -1
K1 = sp.simplify(Rlow(0,1,0,1)/(g[0,0]*g[1,1]))
print("factor-1 sectional curvature (should be -1):", K1)
Kmix = sp.simplify(Rlow(0,2,0,2))   # mixed-plane curvature (should be 0 for a product)
print("mixed-plane R_{0202} (should be 0 for product):", Kmix)

# Rcirc(h)_{ij} = R_{i k j l} h^{kl},  h^{kl}=g^{km}g^{ln}h_{mn}
def Rcirc(h):
    hup = sp.simplify(gi*h*gi)   # h^{kl}
    out = sp.zeros(n,n)
    for i in range(n):
        for j in range(n):
            out[i,j]=sp.simplify(sum(Rlow(i,k,j,l)*hup[k,l] for k in range(n) for l in range(n)))
    return sp.simplify(out)

# DIAGONAL h = dx1^2 - dy1^2
hd = sp.zeros(n,n); hd[0,0]=1; hd[1,1]=-1
# MIXED h = dx1 dx2 - dy1 dy2 (symmetric): entries (0,2)=(2,0)=1/2 ; (1,3)=(3,1)=-1/2
hm = sp.zeros(n,n); hm[0,2]=hm[2,0]=sp.Rational(1,2); hm[1,3]=hm[3,1]=-sp.Rational(1,2)

Rd = Rcirc(hd); Rm = Rcirc(hm)
print("\nRcirc(h_diag) =")
sp.pprint(Rd)
# proportionality to h_diag?
print("Rcirc(h_diag) / h_diag entrywise (nonzero diag entries):",
      sp.simplify(Rd[0,0]/hd[0,0]), sp.simplify(Rd[1,1]/hd[1,1]))
print("\nRcirc(h_mixed) =")
sp.pprint(Rm)
print("\nRcirc(h_mixed) identically zero?", Rm == sp.zeros(n,n))
