uniform float setTime;
uniform float indoor;
vec3 environment(int k,vec3 p,vec3 n,vec3 q,float nl,float vis,float seed){
    int rgb=int(seed);
    vec3 base=vec3((rgb>>16)&255,(rgb>>8)&255,rgb&255)/255.;
    float dusk=sat(setTime),night=sat(setTime-1.);
    vec2 uv=vec2(p.x+.4*p.z,p.y+.71*p.z);
    vec2 grit=texture(field,uv*.39).rg-.5;
    vec3 fill=mix(vec3(.86,.91,1.),vec3(.97,.61,.47),dusk);
    fill=mix(fill,vec3(.34,.39,.69),night);
    float path=step(.9,n.y);
    float ray=p.x+.42*p.z-.75*p.y;
    float pane=smoothstep(.035,.14,abs(fract(ray*.48)-.5));
    float shafts=pane*smoothstep(.14,.49,noise(uv*.014))*(1.-night)*.76;
    vec3 lightColor=fill*(.69+.16*n.y+.15*nl+.11*vis);
    lightColor+=mix(vec3(.19,.16,.09),vec3(.55,.24,.075),dusk)*shafts;
    lightColor+=night*(vec3(.56,.13,.16)*exp(-sq((p.x+2.2)*.41))
                      +vec3(.04,.36,.53)*exp(-sq((p.x-2.)*.42)));
    if(indoor>.5 && night>.5){
        lightColor=vec3(.53,.45,.57)*(.81+.21*nl+.14*n.y+.15*vis);
        lightColor+=vec3(.71,.43,.18)*exp(-.12*sq(p.x-1.72)-.084*sq(p.y-2.73));
        lightColor+=vec3(.21,.32,.58)*exp(-.27*sq(p.x+3.76));
    }
    if(k==404)return base*(1.18+night*.64+dusk*.21);
    if(k==405){
        vec3 sky=mix(vec3(.98,.95,.69),vec3(.11,.64,.96),sat(p.y*.15));
        sky=mix(sky,mix(vec3(1.6,.69,.29),vec3(.38,.16,.64),sat(p.y*.13)),dusk);
        sky=mix(sky,vec3(.07,.053,.21),night);
        float id=hash(vec2(floor(p.x*1.35),1.));
        float windows=step(.6,hash(floor(p.xy*vec2(7.,4.))))*step(.3,fract(p.x*7.))*step(.43,fract(p.y*4.));
        vec3 city=vec3(.18,.225,.34)+.35*id+windows*vec3(.62,.46,.19);
        vec3 glass=mix(sky,city,step(p.y,1.35+id*2.25));
        return glass+.21*base+.11*step(.71,fract(.65*p.x-.31*p.y));
    }
    if(k==406){
        vec2 st=p.xz;
        float lane=step(.39,abs(fract(st.x*.37)-.5))*step(.48,fract(st.y*.46));
        float stripe=step(.27,fract(st.x*1.32))*step(.05,st.y)*step(st.y,2.55);
        vec3 stone=vec3(.18,.20,.31)+grit.r*.086+max(stripe,lane*.56)*vec3(.42,.41,.31);
        float wet=.56+.35*noise(st*.09)+.34*grit.y;
        float x=st.x+.147*grit.x+.035*sin(24.*st.y);
        vec3 sheen=vec3(.92,.15,.21)*exp(-sq((x+1.62)*1.19))
                  +vec3(.08,.63,1.)*exp(-sq((x-1.39)*1.32));
        return stone*(1.-.39*night)+(.17+.65*night)*sheen*wet;
    }
    if(k==401){
        vec2 grainUV=vec2(uv.x,p.y+p.z*.68);
        base*=.84+.35*texture(field,grainUV*vec2(.04,.82)).g;
        if(p.y<.03 && path>.5){
            vec2 plank=p.xz*vec2(.38,2.37);
            plank.x+=.5*mod(floor(plank.y),2.);
            vec2 edge=abs(fract(plank)-.5);
            base*=.87+.23*hash(floor(plank))-.38*smoothstep(.465,.499,max(edge.x,edge.y));
        }
    }
    if(k==403){
        vec2 tile=p.xz*1.19;
        vec2 edge=abs(fract(tile)-.5);
        base*=.9+.14*hash(floor(tile))-.41*smoothstep(.477,.5,max(edge.x,edge.y));
    }
    if(k==408)base*=.94+.11*grit.x+.04*sin(q.x*172.)*cos(q.y*176.);
    if(k==409)base+=.29*pow(1.-sat(dot(n,normalize(eye-p))),3.);
    if(k==402)base*=.97+.08*grit.x;
    return base*lightColor*(1.+.052*grit.y);
}
