// Preserve the enamel detailing and star materials of the rooftop kit.
#undef paint
#define paint(c,k,p,n,l,a,g) stagePaint(c,k,p,n,Q,l,sh,seedValue)
void stagePaint(inout vec3 c,int k,vec3 p,vec3 n,vec3 q,float nl,float vis,float seed) {
    if(k>=401 && k<=409){c=environment(k,p,n,q,nl,vis,seed);return;}
    // 24-bit colors fit exactly in the flat, single-precision material attribute.
    if(k>=301 && k<=305){
        int rgb=int(seed);
        c=vec3((rgb>>16)&255,(rgb>>8)&255,rgb&255)/255.;
        vec2 st=q.xy+q.z*vec2(.47,.81);
        float nap=texture(field,st*.51).g-.5;
        float wrap=.7+.29*n.y+.28*nl*vis;
        float rim=pow(1.-sat(dot(n,normalize(eye-p))),3.);
        if(k==301)c*=vec3(1.21,1.10,1.03)*(.88+.16*n.y+.14*nl*vis+.033*nap);
        if(k==302)c*=wrap+.16*nap+.15*texture(field,st*vec2(.41,.032)).r;
        if(k==303)c*=wrap+.17*nap+.063*sin(st.x*250.)*sin(st.y*250.);
        if(k==304)c*=.93;
        if(k==305)c*=1.22;
        if(k<=303)c+=vec3(.28,.37,.55)*rim+.055*sat(n.y);
        c*=mix(vec3(1.),vec3(1.12,.88,.77),sat(setTime));
        c*=mix(vec3(1.),vec3(.78,.92,1.24),sat(setTime-1.));
        return;
    }
    if(k==121||k==122){
        rooftop(c,101,p,n,q,nl,vis,seed);
        c=k==121?vec3(c.g*1.3,.31*c.b,.23*c.b):vec3(.81*c.g,.46*c.b,1.3*c.g);
        return;
    }
    if(k<200){rooftop(c,k,p,n,q,nl,vis,seed);return;}
    vec2 uv=vec2(p.x+.57*p.z,p.y+.31*p.z);
    float fleck=texture(field,uv*.57).r-.5;
    float shade=.7+.25*nl+.16*n.y+.09*fleck;
    if(k==201||k==210){
        float h=smoothstep(0.,17.,p.y);
        float cloud=noise(p.xy*vec2(.004,.024)+.0004*tm)+.3*noise(p.xy*.027);
        if(k==201)c=mix(vec3(1.,.94,.75),vec3(.11,.61,.99),h);
        else{
            c=mix(vec3(1.4,.48,.15),vec3(.24,.066,.41),h);
            float sun=length(p.xy-vec2(5.3,6.1));
            c+=vec3(1.,.66,.26)*(2.3*(1.-smoothstep(2.2,2.26,sun))+.84*exp(-.31*sun));
        }
        c+=vec3(.49,.34,.28)*smoothstep(.76,1.,cloud);
    }
    if(k==202)c=mix(vec3(.025,.32,.22),vec3(.65,.88,.24),sat(.39*seed+.4*n.y+.33*fleck))*shade;
    if(k==203){
        vec2 tile=p.xz*vec2(1.1,1.86);
        tile.x+=.5*mod(floor(tile.y),2.);
        vec2 d=abs(fract(tile)-.5);
        float leaf=noise(p.xz*.052+.002*tm)+.48*noise(p.xz*.21);
        c=vec3(.98,.79,.59)*(.77+.21*hash(floor(tile))+.19*fleck);
        c*=1.-.41*smoothstep(.475,.50,max(d.x,d.y));
        c*=.68+.37*smoothstep(.51,.84,leaf);
    }
    if(k==204)c=vec3(.48,.24,.16)*shade*(.72+.48*noise(uv*vec2(.76,.024)));
    if(k==205)c=mix(vec3(.95,.14,.39),vec3(1.18,.79,.77),sat(seed+.34*fleck))*shade;
    if(k==211){
        vec2 water=p.xz*vec2(.032,.46);
        float wave=noise(water+vec2(.01,.12)*tm)+.48*noise(water*2.1-.12*tm);
        float streak=exp(-sq((p.x-1.9+1.4*(wave-.74))*.68));
        c=mix(vec3(.1,.14,.37),vec3(.88,.33,.29),sat(wave-.25));
        c+=vec3(1.51,.82,.24)*streak*smoothstep(.57,.94,wave);
    }
    if(k==212)c=mix(vec3(.12,.06,.19),vec3(.4,.14,.24),seed)*shade;
    if(k==213){
        float grain=noise(p.xz*vec2(.052,1.65)+seed)+.27*fleck;
        c=vec3(.85,.41,.24)*(.62+.21*seed+.39*grain);
        c+=vec3(.43,.21,.05)*exp(-sq((p.x-1.15)*1.14))*grain;
    }
    if(k==214)c=vec3(1.,.79,.54)*shade;
    if(k==215)c=vec3(.91,.15,.07)*shade;
}
