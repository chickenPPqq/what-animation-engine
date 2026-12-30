void deform(inout vec3 p, inout vec3 n) {}

#define paint(c,k,p,n,l,a,g) rooftop(c,k,p,n,Q,l,sh,seedValue)
void rooftop(inout vec3 c,int k,vec3 p,vec3 n,vec3 q,float nl,float vis,float row) {
    if(k==110){
        float skyHeight=smoothstep(-2.,14.,p.y);
        c=mix(vec3(.83,.37,.46),vec3(.035,.057,.208),skyHeight);
        c+=vec3(.12,.047,.26)*sin(3.14*skyHeight);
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
        return;
    }
    if(k==112){c=vec3(2.6,1.55,.46);return;}
    if(k==106){c=vec3(1.65,.84,.12)+vec3(.2,.23,.1)*nl;return;}
    if(k==107){c=vec3(.15,.061,.04);return;}
    if(k==104){c=vec3(.65,1.27,1.34);return;}
    if(k==101){
        c=mix(vec3(.025,.36,.5),vec3(.17,.88,.88),smoothstep(-.46,.48,q.y));
        if(abs(q.z-.465)<.001 && abs(q.x)>.54 && abs(q.y)>.39)
            c*=.28+.72*smoothstep(.013,.022,length(abs(q.xy)-vec2(.556,.43)));
    }
    if(k==102)c=vec3(1.,.49,.105);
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
    }
    float rim=pow(1.-sat(dot(n,normalize(eye-p))),3.);
    c*=vec3(.57,.63,.85)+.36*vis*max(0.,nl);
    c+=vec3(.066,.25,.39)*rim;
    vec3 rayToStar=burst-p;
    float glow=(.15+max(0.,dot(n,normalize(rayToStar))))/(.25+dot(rayToStar,rayToStar));
    c+=vec3(1.,.49,.1)*glow*(k==102?.13:.38);
}
