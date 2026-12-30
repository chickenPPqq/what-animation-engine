// Only included in the model fragment shader when Scene.lighting is set.
uniform vec3 waKey, waFill, waRim, waPoint;
uniform float waSoftness;

float waVisibility(vec3 p) {
    vec3 uvz=.5+.5*(localSun*vec4(p,1.)).xyz;
    float edge=max(abs(uvz.x-.5),abs(uvz.y-.5));
    if(edge>.498 || uvz.z<0. || uvz.z>1.) return 1.;
    uvz.z-=.00086;
    float visibility=0.;
    // The local shadow projection spans 24 world units across the texture.
    float radius=waSoftness/24.;
    for(int i=0;i<16;i++) {
        float a=2.399963*float(i);
        vec2 tap=radius*sqrt((float(i)+.5)/16.)*vec2(cos(a),sin(a));
        visibility+=texture(actor,uvz+vec3(tap,0.));
    }
    return mix(visibility/16.,1.,smoothstep(.42,.498,edge));
}

vec3 waShade(vec3 base,vec4 mat,vec3 p,vec3 q,vec3 n,float visibility) {
    if(mat.x<0.) return base;
    if(mat.w>.5) visibility=min(visibility,waVisibility(p));
    // Sample in part space so the texture moves with the mesh.
    vec2 uv=q.xy+vec2(.51,.78)*q.z;
    vec2 fleck=textureLod(field,uv*.21,0.).gb-.5;
    base*=1.+mat.z*(fleck.x+fleck.y*.34);
    vec3 view=normalize(eye-p);
    vec3 reflection=reflect(-view,n);
    float fresnel=pow(1.-sat(dot(view,n)),3.);
    float gloss=1.-mat.x;
    vec3 spec=mix(vec3(.21),base,mat.y);
    float sunDot=sat(dot(light,n));
    float shininess=exp2(2.+7.*gloss);
    vec3 diffuse=base*(1.-.62*mat.y);
    vec3 result=diffuse*(waFill*(.86+.27*n.y)+waKey*sunDot*visibility);
    result+=spec*mat.y*waFill*.43;
    result+=spec*waKey*gloss*pow(sat(dot(reflection,light)),shininess)*visibility;
    result+=waRim*(.31+.69*gloss)*fresnel*(.68+.32*n.y);
    // A narrow sky reflection rolls across polished surfaces as the camera turns.
    float band=reflection.y+.39*reflection.x;
    result+=spec*waRim*gloss*gloss*(.31+1.72*exp(-sq((band-.27)/(.055+.17*mat.x))));
    vec3 delta=burst-p;
    float d2=dot(delta,delta);
    vec3 toward=delta*inversesqrt(max(d2,1.e-6));
    float facing=sat(dot(toward,n));
    float highlight=pow(sat(dot(reflection,toward)),shininess*.48);
    vec3 bounce=vec3(.24)+.69*diffuse;
    result+=waPoint*(bounce*(.16+facing)+spec*gloss*highlight*facing)/(.31+d2);
    // Compress bright reflected light together across RGB to preserve the hue.
    // Emissive materials outside the surface map still drive the bloom pass.
    float peak=max(result.r,max(result.g,result.b));
    return result/(1.+.78*max(peak-.96,0.));
}
