graph={
    'A':{'B':2,'C':10},
    'B':{'C':3},
    'C':{}
}
A=0
B=999
C=999
visited=[]
visited.append('A')
if A+graph['A']['B']<B:
    B=A+graph['A']['B']
if A+graph['A']['C']<C:
        C=A+graph['A']['C']
visited.append('B')
if B+graph['B']['C']<C:
    C=B+graph['B']['C']
visited.append('C')
print("A=",A)
print("B=",B)
print("C=",C)