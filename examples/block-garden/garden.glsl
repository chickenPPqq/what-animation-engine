void deform(inout vec3 p,inout vec3 n){}
float speck(vec2 p){
    vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float grain(vec2 p){
    vec2 u=fract(p), i=floor(p);
    u=u*u*(3.-2.*u);
    return mix(mix(speck(i),speck(i+vec2(1,0)),u.x),
               mix(speck(i+vec2(0,1)),speck(i+1.),u.x),u.y);
}
// Filter the path shadow more broadly than the contact at the boots.
float filteredPath(vec3 p){
    vec3 s=.5+.5*(solar*vec4(p,1.)).xyz;
    s.z-=.0017;
    float vis=0.;
    for(int i=0;i<24;i++){
        float a=float(i)*2.39996;
        vec2 offset=vec2(cos(a),sin(a))*sqrt((float(i)+.5)/24.)*.0044;
        vis+=texture(shade,s+vec3(offset,0.));
    }
    return vis/24.;
}
vec3 canopy(vec3 p,vec3 n,int mat,float vis){
    vec2 uv=p.xz-light.xz*p.y/light.y;
    uv+=.055*vec2(sin(1.5*tm+uv.y*2.),cos(tm+uv.x));
    float leaf=.45*grain(uv*1.52)+.35*grain(uv*4.9)+.2*grain(uv*10.+.24*tm);
    float hole=smoothstep(.39,.625,leaf);
    bool path=mat==105;
    if(path)vis=filteredPath(p);
    float key=mix(.61*hole,.64+.36*hole,vis);
    if(mat<=104 || mat==107)key=.46+.54*key;
    vec3 lit=mix(vec3(.62,.69,.84),vec3(1.24,1.12,.93),key);
    float rim=pow(1.-sat(dot(normalize(eye-p),n)),3.);
    return lit+gold*(.18*rim+.09)*max(0.,dot(n,light))*key;
}

// Q follows each rigid part, so the finish stays attached during rotation.
#define paint(c,k,p,n,l,a,g) gardenPaint(c,k,p,n,Q,l,sh)
void gardenPaint(inout vec3 col,int k,vec3 p,vec3 n,vec3 q,float nl,float shadeFactor){
    vec2 uv=q.xy;
    float light=.86+.13*n.y-.12*n.x+.08*nl;
    if(k==101){
        col=mix(vec3(.02,.53,.56),vec3(.09,.85,.77),smoothstep(-.46,.49,q.y));
        col+=.045*(grain(uv*57.)-.5);
        if(abs(q.z)>.30 && abs(q.z)<.31){
            vec2 corner=abs(uv)-vec2(.394,.336);
            col=mix(col,vec3(.06,.28,.33),1.-smoothstep(.015,.024,length(corner)));
            if(abs(uv.x)<.19 && abs(uv.y+.197)<.048 && abs(fract(uv.x*17.)-.5)<.24)
                col*=.47;
        }
        if(abs(q.z-.21)<.002 && abs(q.y+.19)<.037)col=vec3(.98,.84,.47);
        if(abs(q.z-.465)<.001 && abs(q.x)>.548 && abs(q.y)>.403)
            col+=.34*(1.-smoothstep(.01,.023,length(abs(uv)-vec2(.557,.421))));
    }
    if(k==102){
        col=vec3(1.,.55,.095)+.11*q.y+.1*max(n.y,0.);
        if(abs(q.z-.23)<.003 && q.y<-.05)col=vec3(.09,.14,.21);
    }
    if(k==103){
        col=vec3(.072,.12,.208);
        if(abs(q.z-.0325)<.001){
            col+=vec3(.05,.13,.19)*smoothstep(-.24,.39,uv.y);
            col+=vec3(.065,.10,.12)*(1.-smoothstep(.045,.066,abs(uv.x-.51*uv.y+.35)));
            col+=.012*sin(uv.y*232.);
        }else if(abs(q.z-.22)<.002){
            col+=.059*step(.45,fract(q.y*8.))*step(.22,abs(q.y));
        }
    }
    if(k==104){col=vec3(.94,1.09,.96);return;}
    if(k==105){
        vec2 tile=p.xz*vec2(1.2,2.14);
        tile.x+=.5*mod(floor(tile.y),2.);
        vec2 d=abs(fract(tile)-.5);
        float edge=max(d.x,d.y);
        float mottling=.09*grain(p.xz*6.)+.055*grain(p.xz*76.);
        col=mix(vec3(.77,.57,.43),vec3(.97,.81,.63),speck(floor(tile))*.68)+mottling;
        col*=1.-.22*smoothstep(.465,.499,edge);
        col*=1.-.18*smoothstep(1.22,1.7,abs(p.x));
        col*=1.-.45*exp(-dot(vec2(p.x,p.z-1.28*tm)*vec2(2.,3.),vec2(p.x,p.z-1.28*tm)*vec2(2.,3.)));
    }
    if(k==106||k==110||k==111){
        vec2 leaf=vec2(p.x+p.z*.62,p.y+p.z*.37);
        float patchValue=.57*grain(leaf*3.)+.43*speck(floor(leaf*8.));
        col=mix(vec3(.03,.27,.25),vec3(.59,.86,.31),patchValue*.85+.2*n.y);
        if(k==111)col+=vec3(.2,.17,.025);
    }
    if(k==107)col=vec3(1.,.19,.18)+vec3(0.,.32,.09)*abs(n.x);
    if(k==108)col=vec3(.39,.22,.155)+.13*grain(vec2(p.x+p.z,p.y*.07)*26.);
    if(k==112){col=vec3(1.15,.93,.54);return;}
    if(k==113)col=vec3(.43,.64,.75)+.12*step(.5,fract(p.y*2.))*step(.34,fract(p.x*3.));
    if(k>=101 && k<=113)col*=light*canopy(p,n,k,shadeFactor);
}
