uniform float studioTone;
#undef paint
#define paint(c,k,p,n,l,a,g) studioPaint(c,k,p,n,Q,l,sh,seedValue)
void studioPaint(inout vec3 c,int k,vec3 p,vec3 n,vec3 q,float nl,float vis,float seed){
    if(k<310){stagePaint(c,k,p,n,q,nl,vis,seed);return;}
    vec3 accent=studioTone<.5?vec3(.08,.94,.97):
                studioTone<1.5?vec3(1.,.29,.54):vec3(.77,1.,.19);
    vec3 base=studioTone<.5?vec3(.036,.081,.21):
              studioTone<1.5?vec3(.21,.042,.22):vec3(.122,.067,.313);
    vec2 st=p.xy-vec2(0.,2.);
    if(k==310){
        float d=length(st);
        float angle=atan(st.y,st.x);
        c=base*(.57+.74*exp(-.14*d*d))+.26*accent*exp(-.49*d*d);
        c+=.22*accent*exp(-sq((d-2.01)*3.));
        c+=.42*accent*(1.-smoothstep(.009,.018,abs(d-2.05)));
        c+=.28*accent*(1.-smoothstep(.047,.066,abs(d-2.19)))*step(.78,fract(angle*21.-tm*.31));
        c+=.11*accent*(1.-smoothstep(.025,.066,length(fract(st*3.1)-.5)));
        c+=.035*texture(field,st*.034).g;
    }
    if(k==311){
        c=base*.58+.062*accent*step(.983,max(fract(p.x*1.6),fract(p.z*1.6)));
        c+=accent*.29*exp(-sq((length(p.xz)-1.54)*3.));
    }
    if(k==312)c=base*1.4+.08*n.x;
    if(k==313)c=accent*1.57;
    if(k==314){
        float d=length(p.xz);
        c=base+.17+.092*accent*exp(-sq((d-1.32)*5.));
        c+=.43*accent*step(1.317,d)*step(d,1.335);
        c*=1.-.69*exp(-dot(p.xz,p.xz)*3.9);
    }
}
