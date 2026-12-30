void deform(inout vec3 p, inout vec3 n) {}

#ifdef WHAT_CINEMATIC
// Mip-filtered multiscale stone and damp patches in world space.
vec3 roofTile(vec3 p) {
    vec2 uv=p.xz;
    vec2 tile=uv*vec2(1.26,2.08)+vec2(.19,.45);
    tile.x+=.5*mod(floor(tile.y),2.);
    float variation=hash(floor(tile));
    vec2 local=fract(tile);
    vec2 dist=min(local,1.-local)/vec2(1.26,2.08);
    vec3 rough=texture(field,uv*.30).rgb-.5;
    vec3 grit=texture(field,uv*1.24).rgb-.5;
    float edge=min(dist.x,dist.y)+rough.y*.009+grit.y*.005;
    float aa=max(.001,.00053*length(p-eye));
    float joint=smoothstep(.005-aa,.005+aa,edge);
    float lip=1.-smoothstep(.006,.022+aa,edge);
    vec3 slate=mix(vec3(.095,.121,.201),vec3(.21,.213,.31),variation);
    slate*=1.+.42*rough.x+.21*rough.y+.37*grit.y+.24*grit.z;
    slate+=.09*smoothstep(.16,.41,grit.x+.32*rough.y);
    slate*=mix(.22,1.,joint);
    slate+=vec3(.086,.105,.14)*lip*joint*step(.5,dist.x<dist.y?local.x:local.y);

    // Reflected bulbs follow the camera across the paving. Break their
    // streaks up with the same grain and joints used for the stone.
    vec3 ray=p-eye;
    float zRatio=(-2.66-p.z)/min(ray.z,-.01);
    float x=p.x+ray.x*zRatio+rough.y*.094+grit.x*.05;
    float y=eye.y*zRatio;
    float socketId=floor(x/.29+.5);
    float h=1.222+.22*cos(socketId*.523599);
    float reflection=exp(-sq((x-.29*socketId)/.073)-sq((y-h)/.44));
    float damp=smoothstep(.33,.75,texture(field,uv*vec2(.051,.097)).r+.22*rough.x);
    slate+=vec3(.48,.218,.061)*reflection*(.18+.82*damp)*joint;
    slate+=vec3(.123,.055,.095)*damp*joint;
    slate+=vec3(.15,.071,.038)*exp(-sq((uv.y+2.33)/.53));
    float boot=length(vec2(max(0.,abs(uv.x)-.44),max(0.,abs(uv.y)-.19)));
    slate*=1.-.7*exp(-boot*12.);
    slate*=1.-.82*exp(-sq((abs(uv.x)-1.93)/.68)-sq((uv.y+1.82)/.44));
    return slate;
}

vec3 cityFacade(vec3 p,vec3 q,vec3 n,float row) {
    float faceX=abs(n.x);
    float id=hash(floor((p-q).xz*7.));
    vec2 uv=vec2(mix(q.x,q.z,faceX),q.y);
    uv*=vec2(id>.55?5.7:3.55,2.32+.8*id);
    uv+=vec2(.5,.22);
    vec2 panel=floor(uv);
    vec2 d=abs(fract(uv)-.5);
    float chance=hash(panel+id*92.);
    float lit=smoothstep(.47,.63,chance);
    float pane=(1.-smoothstep(.29,.38,d.x))*(1.-smoothstep(.25,.34,d.y));
    float blind=step(fract(uv.y),.5+.45*hash(panel+12.));
    vec3 stone=mix(vec3(.045,.057,.14),vec3(.21,.123,.25),id);
    stone*=.96-.33*faceX+.24*n.y;
    stone*=1.-.37*smoothstep(.37,.49,d.y);
    stone+=vec3(.092,.055,.095)*smoothstep(.42,.5,d.x);
    vec3 tint=mix(vec3(.32,.7,1.05),vec3(1.3,.68,.27),hash(panel+id*42.));
    vec3 glass=mix(vec3(.027,.04,.105),tint*(.54+.4*chance),lit);
    glass*=.5+.5*blind;
    if(id<.5)glass*=.54+.46*smoothstep(.015,.056,d.x);
    vec3 c=mix(stone,glass,pane*(1.-abs(n.y)));
    float haze=smoothstep(4.,22.,-p.z);
    return mix(c,vec3(.62,.265,.49),haze*.55)+vec3(.037,.013,.045)*row;
}
#endif

#define paint(c,k,p,n,l,a,g) rooftop(c,k,p,n,Q,l,sh,seedValue)
void rooftop(inout vec3 c,int k,vec3 p,vec3 n,vec3 q,float nl,float vis,float row) {
    if(k==110){
        float skyHeight=smoothstep(-2.,14.,p.y);
        c=mix(vec3(.83,.37,.46),vec3(.035,.057,.208),skyHeight);
        c+=vec3(.12,.047,.26)*sin(3.14*skyHeight);
#ifdef WHAT_CINEMATIC
        vec2 cloud=p.xy*vec2(.0028,.013)+vec2(-.00018*tm,.11);
        cloud.y+=.0013*p.x+.006*sin(.49*p.x);
        float haze=.57*noise(cloud)+.26*noise(cloud*2.1)+.17*noise(cloud*5.7);
        c=mix(vec3(.99,.39,.35),vec3(.024,.043,.164),smoothstep(-3.,11.,p.y));
        c+=vec3(.28,.064,.4)*sin(3.14*skyHeight);
        c+=vec3(.215,.106,.121)*smoothstep(.42,.74,haze)*(1.-.7*skyHeight);
        c+=vec3(.11,.052,.017)*exp(-sq((p.y-5.1)/1.65));
#endif
        vec2 cell=p.xy*1.6;
        float seed=hash(floor(cell));
        float d=length(fract(cell)-.23-.54*vec2(seed,hash(floor(cell)+13.)));
        if(seed>.69)c+=(1.-smoothstep(.009,.062,d))*(.64+.32*sin(tm*3.+seed*189.));
        return;
    }
    if(k==111){
#ifdef WHAT_CINEMATIC
        c=cityFacade(p,q,n,row);
#else
        vec2 uv=vec2(p.x+p.z,p.y)*vec2(4.3,3.1);
        vec2 edge=abs(fract(uv)-.5);
        float window=step(edge.x,.29)*step(edge.y,.29)*step(.72,hash(floor(uv)));
        c=vec3(.065,.074,.19)+vec3(.068,.029,.072)*row;
        c+=window*vec3(.89,.54,.24)*(.79-.14*row)*(1.-abs(n.y));
#endif
        return;
    }
#ifdef WHAT_CINEMATIC
    if(k==113){c=vec3(.071,.078,.144)+row*vec3(.109,.051,.097)+.052*n.y;return;}
    if(k==114){c=mix(vec3(.21,.86,.98),vec3(1.64,.26,.21),row);return;}
    if(k==115){
        c=vec3(.33,.15,.106)*(.73+.25*nl+.35*noise(p.xy*vec2(.06,.75)));
        c*=.69+.31*smoothstep(.02,.092,abs(fract(p.x*4.)-.5));
        return;
    }
    if(k==116){c=vec3(.12,.12,.24)+vec3(.41,.27,.19)*sat(.48+n.y);return;}
    if(k==117){
        c=mix(vec3(.032,.127,.193),vec3(.132,.458,.324),row);
        c*=.87+.34*n.y+.28*nl;
        c+=vec3(.24,.11,.06)*sat(n.y)*sat(n.z);
        return;
    }
    if(k==118){c=mix(vec3(1.04,.16,.31),vec3(1.16,.82,.25),row)*(.87+.32*nl);return;}
#endif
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
#ifdef WHAT_CINEMATIC
        c=roofTile(p);
#else
        vec2 tile=p.xz*vec2(1.2,2.2);
        tile.x+=.5*mod(floor(tile.y),2.);
        vec2 edge=abs(fract(tile)-.5);
        c=vec3(.19,.22,.41)+hash(floor(tile))*.04;
        c*=1.-.42*smoothstep(.46,.5,max(edge.x,edge.y));
        c*=1.-.67*exp(-dot(p.xz*p.xz,vec2(3.,7.)));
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
