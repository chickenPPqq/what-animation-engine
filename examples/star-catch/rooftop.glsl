void deform(inout vec3 p, inout vec3 n) {}

#define paint(c,k,p,n,l,a,g) rooftop(c,k,p,n,Q,l,sh,seedValue)
void rooftop(inout vec3 c,int k,vec3 p,vec3 n,vec3 q,float nl,float vis,float row) {
    if(k==110){
        float skyHeight=smoothstep(-2.,14.,p.y);
        c=mix(vec3(.83,.37,.46),vec3(.035,.057,.208),skyHeight);
        c+=vec3(.12,.047,.26)*sin(3.14*skyHeight);
#ifdef WHAT_CINEMATIC
        vec2 cloud=p.xy*vec2(.011,.035);
        float haze=noise(cloud)+.38*noise(cloud*2.1);
        c=mix(vec3(.99,.39,.35),vec3(.024,.043,.164),smoothstep(-3.,11.,p.y));
        c+=vec3(.28,.064,.4)*sin(3.14*skyHeight)+vec3(.13,.10,.13)*(haze-.62);
#endif
        vec2 cell=p.xy*1.6;
        float seed=hash(floor(cell));
        float d=length(fract(cell)-.23-.54*vec2(seed,hash(floor(cell)+13.)));
        if(seed>.69)c+=(1.-smoothstep(.009,.062,d))*(.64+.32*sin(tm*3.+seed*189.));
        return;
    }
    if(k==111){
        vec2 uv=vec2(p.x+p.z,p.y)*vec2(4.3,3.1);
        vec2 edge=abs(fract(uv)-.5);
        float window=step(edge.x,.29)*step(edge.y,.29)*step(.72,hash(floor(uv)));
        c=vec3(.065,.074,.19)+vec3(.068,.029,.072)*row;
        c+=window*vec3(.89,.54,.24)*(.79-.14*row)*(1.-abs(n.y));
#ifdef WHAT_CINEMATIC
        vec3 tint=mix(vec3(.44,.68,1.),vec3(1.45,.67,.34),hash(floor(uv)+6.));
        c=vec3(.055,.063,.157)+window*tint*(1.-abs(n.y));
        c+=vec3(.36,.13,.30)*smoothstep(4.,16.,-p.z);
        c+=vec3(.18,.07,.08)*exp(-.32*abs(p.y-1.));
#endif
        return;
    }
    if(k==112){c=vec3(2.6,1.55,.46);return;}
    if(k==106){c=vec3(1.65,.84,.12)+vec3(.2,.23,.1)*nl;return;}
    if(k==107){c=vec3(.15,.061,.04);return;}
    if(k==104){c=vec3(.65,1.27,1.34);return;}
    if(k==101){
        c=mix(vec3(.025,.36,.5),vec3(.17,.88,.88),smoothstep(-.46,.48,q.y));
#ifdef WHAT_CINEMATIC
        if(abs(abs(q.z)-.465)<.001){
            vec2 bevel=vec2(.595,.47)-abs(q.xy);
            float edge=min(bevel.x,bevel.y);
            c+=vec3(.31,.56,.64)*(1.-smoothstep(.003,.017,edge));
            c*=.68+.32*smoothstep(.001,.006,abs(edge-.029));
        }
        if(abs(q.z-.305)<.001){
            vec2 d=abs(q.xy)-vec2(.40,.376);
            c*=.28+.72*smoothstep(.014,.023,length(d));
            float grille=step(abs(q.y+.172),.053)*step(abs(q.x),.17);
            c*=1.-.57*grille*step(.47,fract(q.x*21.));
        }
        if(abs(q.z-.16)<.001 && abs(q.y+.272)<.032) c=vec3(1.,.76,.34);
#endif
        if(abs(q.z-.465)<.001 && abs(q.x)>.54 && abs(q.y)>.39)
            c*=.28+.72*smoothstep(.013,.022,length(abs(q.xy)-vec2(.556,.43)));
    }
    if(k==102)c=vec3(1.,.49,.105);
#ifdef WHAT_CINEMATIC
    if(k==102){
        c=vec3(1.36,.68,.13)*(.97+.03*sin(q.y*268.));
        if(abs(q.z-.23)<.001 && q.y<-.054)c=vec3(.17,.21,.36);
    }
#endif
    if(k==103){
        c=vec3(.055,.077,.165);
        if(abs(q.z-.0325)<.001){
            c+=vec3(.025,.115,.15)*smoothstep(-.25,.36,q.y);
            c+=.058*(1.-smoothstep(.04,.064,abs(q.x-q.y*.55+.33)));
            c+=.014*cos(q.y*224.);
        }
    }
    if(k==105){
        vec2 tile=p.xz*vec2(1.2,2.2);
        tile.x+=.5*mod(floor(tile.y),2.);
        vec2 edge=abs(fract(tile)-.5);
        c=vec3(.19,.22,.41)+hash(floor(tile))*.04;
        c*=1.-.42*smoothstep(.46,.5,max(edge.x,edge.y));
        c*=1.-.67*exp(-dot(p.xz*p.xz,vec2(3.,7.)));
#ifdef WHAT_CINEMATIC
        c*=vec3(.58,.55,.49);
#endif
    }
#ifndef WHAT_CINEMATIC
    float rim=pow(1.-sat(dot(n,normalize(eye-p))),3.);
    c*=vec3(.57,.63,.85)+.36*vis*max(0.,nl);
    c+=vec3(.066,.25,.39)*rim;
    vec3 rayToStar=burst-p;
    float glow=(.15+max(0.,dot(n,normalize(rayToStar))))/(.25+dot(rayToStar,rayToStar));
    c+=vec3(1.,.49,.1)*glow*(k==102?.13:.38);
#endif
}
