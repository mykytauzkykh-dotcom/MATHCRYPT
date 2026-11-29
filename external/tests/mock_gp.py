#!/usr/bin/env python3
# Usage: GP_EXE="python3 external/tests/mock_gp.py" is NOT supported; copy to an executable file named gp.
# MOCK of the gp executable for plumbing tests only. Evaluates the generated lines in Python. NOT PARI/GP.
import sys, re, math
args=[a for a in sys.argv[1:] if not a.startswith('-')]
src=open(args[0]).read() if args else sys.stdin.read()
def jac(a,n):
    a%=n;r=1
    while a:
        while a%2==0:
            a//=2
            if n%8 in(3,5): r=-r
        a,n=n,a
        if a%4==3 and n%4==3: r=-r
        a%=n
    return r if n==1 else 0
def fac(n):
    f={};d=2
    while d*d<=n:
        while n%d==0:f[d]=f.get(d,0)+1;n//=d
        d+=1
    if n>1:f[n]=f.get(n,0)+1
    return f
def phi(n):
    r=n
    for p in fac(n): r=r//p*(p-1)
    return r
def carm(n):
    l=1
    for p,e in fac(n).items():
        c=(2**(e-2) if p==2 and e>=3 else p**(e-1)*(p-1))
        l=l*c//math.gcd(l,c)
    return l
def isp(n):
    if n<2:return 0
    for p in(2,3,5,7,11,13,17,19,23,29,31,37,41):
        if n%p==0:return int(n==p)
    d=n-1;s=0
    while d%2==0:d//=2;s+=1
    for a in(2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53):
        x=pow(a,d,n)
        if x in(1,n-1):continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1:break
        else:return 0
    return 1
def crt(L):
    x,M=0,1
    for r,m in L:
        g=math.gcd(M,m)
        if (r-x)%g:return "NONE"
        l=M//g*m
        while x%m!=r%m:x+=M
        x%=l;M=l
    return f"{x} {M}"
out=[]
for line in src.split('\n'):
    m=re.match(r'print\((.*)\);$',line.strip())
    if not m: continue
    e=m.group(1)
    if e=='version()': out.append('[2, 99, 0]  (MOCK)');continue
    f,a=re.match(r'(\w+)\((.*)\)',e).groups() if not e.startswith('lift') else ('lift',e)
    if f=='lift':
        b,mm,ex=re.match(r'lift\(Mod\((-?\d+),(\d+)\)\^(\d+)\)',e).groups();out.append(pow(int(b),int(ex),int(mm)));continue
    if f=='mcFac':
        fx=fac(int(a));ks=sorted(fx);out.append('['+', '.join(map(str,ks))+'] ['+', '.join(str(fx[k]) for k in ks)+']');continue
    if f=='mcRoots':
        n=int(a);ph=phi(n)
        def order(g):
            k,x=1,g%n
            while x!=1%n: x=x*g%n;k+=1
            return k
        rs=[g for g in (range(0,1) if n==1 else range(1,n)) if math.gcd(g,n)==1 and order(g)==ph]
        out.append(f"{1 if rs else 0} {ph} [{', '.join(map(str,rs))}]");continue
    if f=='mcPell':
        D=int(a);a0=math.isqrt(D);m,d,q=0,1,a0;h1,h0,k1,k0=1,a0,0,1
        while h0*h0-D*k0*k0!=1:
            m=d*q-m;d=(D-m*m)//d;q=(a0+m)//d;h1,h0=h0,q*h0+h1;k1,k0=k0,q*k0+k1
        out.append(f"{h0} {k0}");continue
    if f=='mcCrt':
        L=[(int(r),int(mm)) for r,mm in re.findall(r'Mod\((-?\d+),(\d+)\)',a)];out.append(crt(L));continue
    if f=='gcdext':
        x,y=map(int,re.match(r'(-?\d+),(-?\d+)\)\[3',a+')').groups()) if False else map(int,re.findall(r'-?\d+',a)[:2]);out.append(math.gcd(x,y));continue
    A=list(map(int,re.findall(r'-?\d+',a)))
    out.append({'gcd':lambda:math.gcd(*A),'mcInv':lambda:(pow(A[0],-1,A[1]) if math.gcd(A[0],A[1])==1 else 'ERR'),
      'isprime':lambda:isp(A[0]),'ispseudoprime':lambda:isp(A[0]),'kronecker':lambda:jac(*A),'eulerphi':lambda:phi(A[0]),
      'mcCarm':lambda:carm(A[0]),'sqrtint':lambda:math.isqrt(A[0])}[f]())
print('\n'.join(map(str,out)))
