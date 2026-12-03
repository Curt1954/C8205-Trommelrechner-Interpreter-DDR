               start
               000   beginn
               equ   02000
beginn:        020   0
a:             dw    1
b:             dw    2
c:             dw    3
k:             abs   0100
o1:            da    a
o2:            da    a+5
o3:            da    a-b+c
o4:            da    a+k
o5:            da    *
o6:            da    a-1
o7:            da    a+b-c
o8:            da    c-b+a+5
ende:          end
