#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;
struct Camera {float3 eye,f,r,u;float4 par;float2 jitter;float4 lens,area;};
struct Surface {uchar4 rgbk,normal;};
struct Vary {float4 clip [[position]];float3 world;float2 drop;float3 n;float3 col [[flat]];uint k [[flat]];};
constant float3 sun=float3(-.67431,.61767,-.40469);
constant float2 wind=float2(-.82,.57);
float hash(float2 p){
 uint2 i=as_type<uint2>(int2(floor(p)));
 uint h=i.x*1597334677u+i.y*3812015801u;h^=h>>16;h*=0x7feb352du;h^=h>>15;h*=0x846ca68bu;h^=h>>16;return float(h)*2.3283064e-10;
}
float noise(float2 v){
 float2 u=fract(v);u=u*u*(3.-2.*u);
 return mix(mix(hash(v),hash(v+float2(1,0)),u.x),mix(hash(v+float2(0,1)),hash(v+1),u.x),u.y);
}
float fbm(float2 p){
 return .51*noise(p)+.257*noise(2.19*p)+.137*noise(4.71*p)+.064*noise(9.8*p)+.032*noise(21.2*p);
}
// The sun in the measured latitude-longitude environment is at (2458,590).
// Lock the solar disc to the direct-light direction while the lower clouds drift.
float2 envUV(float3 v){
 return float2(.93612+atan2(v.x,v.z)*.15915494,.5-asin(clamp(v.y,0.,1.))*.31831);
}
float3 sky(float3 r,float time,texture2d<float> clouds){
 constexpr sampler sp(coord::normalized,s_address::repeat,t_address::clamp_to_edge,filter::linear,mip_filter::linear);
 float cs=saturate(dot(r,sun));
 float3 v=normalize(r+float3(.0021,0,-.0018)*(time-26.)*saturate(r.y)*(1.-smoothstep(.74,.966,cs)));
 float3 rad=clouds.sample(sp,envUV(v),level(.18)).rgb;
 float3 haze=mix(float3(.828,.89,.943),float3(1.,.968,.888),pow(cs,5.));
 float3 light=sqrt(rad*float3(1.42,1.47,1.52));
 // Reduce pale horizon scatter where the sky is blue. Preserve bright clouds.
 float blue=smoothstep(.021,.206,light.b-light.r)*(1.-smoothstep(.79,.99,cs));
 light*=mix(float3(1.),float3(0.7112,0.9202,1.1197),blue);
 haze*=mix(float3(1.),float3(0.8961,0.9874,1.0441),1.-pow(cs,3.));
 float3 out=mix(haze,light,smoothstep(-.064,.183,r.y)*.973)+float3(.062,.051,.037)*pow(cs,11.);
 // Real sunset transition for the rebuilt 100-second render.
 float dusk=smoothstep(64.,72.,time)*(1.-smoothstep(86.,100.,time));
 out=mix(out,out*float3(1.12,.76,.48)+float3(.08,.018,.004),.62*dusk);
 return out;
}
struct Instance {float4 pos,rot;};
float3 transform(float3 p,float4 r){
 return float3(p.x*r.x-p.z*r.y,p.y*r.z,p.z*r.x+p.x*r.y);
}
float3 lightUV(float3 p,float4 area){
 float2 q=p.xz-sun.xz/sun.y*p.y;
 return float3((q-area.xy)/area.z+.5,.87-p.y/310.);
}
vertex float4 sunlight(uint id [[vertex_id]],uint instance [[instance_id]],device const packed_float3*xyz [[buffer(0)]],constant float4&area [[buffer(1)]],device const Instance*grove [[buffer(2)]]){
 float3 p=xyz[id];
 if(instance>0){Instance tr=grove[instance];p=transform(p,tr.rot)+tr.pos.xyz;}
 float3 q=lightUV(p,area);return float4(q.x*2-1,1-q.y*2,q.z,1);
}
float visibility(float3 p,float3 n,depth2d<float> sm,depth2d<float> detail,float4 area){
 constexpr sampler cmp(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
 float3 q=lightUV(p+sun*.013+n*.012,area);
 if(any(abs(q.xy-.5)>.495)){
  q=lightUV(p+sun*.074+n*.052,float4(0,80,1880,0));if(any(abs(q.xy-.5)>.498))return 1.;
  return sm.sample_compare(cmp,q.xy,q.z);
 }
 // Approximate the angular size of the solar disc by growing the penumbra with blocker distance.
 constexpr sampler dep(coord::normalized,address::clamp_to_edge,filter::nearest);
 float separation=0.,count=0.;
 for(int j=0;j<5;j++){
    float angle=j*2.4;
    float z=detail.sample(dep,q.xy+float2(cos(angle),sin(angle))*(.054/area.z));
    float dy=(q.z-z)*310.;
    if(dy>.09){separation+=min(dy,17.);count+=1.;}
 }
 float penumbra=.021+.0108*separation/max(count,1.);
 float l=0.;
 for(int i=0;i<12;i++){
    float angle=i*2.4+.78;
    float2 v=float2(cos(angle),sin(angle))*sqrt((i+.5)/12.);
    l+=detail.sample_compare(cmp,q.xy+v*(.000113+penumbra/area.z),q.z);
 }
 return l/12.;
}
float3 rotateWing(float3 p,uint side,float phase,float amp){
 float s=side==1?-1.:1.;
 float a=abs(p.x); float outer=smoothstep(.119,.335,a);
 float flap=sin(phase); float fold=saturate(cos(phase)*1.22)*amp;
 float angle=.165+amp*(.932*flap+outer*.38*sin(phase-1.18));
 float r=(a-.045)*(1.-.26*fold*outer);
 float h=p.y-.014;
 p.x=s*(.045+r*cos(angle)-h*sin(angle));
 p.y=.014+h*cos(angle)+r*sin(angle);p.z-=.051*fold*outer;
 float e=smoothstep(.06,.15,a),w=smoothstep(.15,.26,a);
 p.z-=fold*(.038*e-.028*w);
 p.y+=cos(phase-.4)*amp*(.026*e-.017*w);
 return p;
}
float3 bird(float3 p,uint k,float time,device const float4*paths,float offset=0.){
 uint i=(k-40)/3,j=(k-40)%3;
 float ft=clamp(time*60.,0.,8698.999);uint slot=2*(uint(ft)*12+i);
 float4 path=mix(paths[slot],paths[slot+24],fract(ft)),motion=mix(paths[slot+1],paths[slot+25],fract(ft));
 float yaw=path.w,bank=motion.x,phase=motion.y+offset,amp=motion.z;
 if(path.y<0.)return float3(0,-150,20);
 if(j>0)p=rotateWing(p,j,phase,amp);
 if(p.z<-.09)p.y+=(-.09-p.z)*(.14*amp*sin(phase-.57)+.21*sin(motion.w));
 p.xy=float2(p.x*cos(bank)-p.y*sin(bank),p.x*sin(bank)+p.y*cos(bank));
 p.xz=float2(p.x*cos(yaw)+p.z*sin(yaw),p.z*cos(yaw)-p.x*sin(yaw));
 return path.xyz+p;
}
float4 pose(device const float4*paths,float t,uint i){float ft=clamp(t*60.,0.,8698.999);uint j=uint(ft)*24+i*2;return mix(paths[j],paths[j+24],fract(ft));}
// A matched slow-motion shutter clock for ripples, wind, scales and droplets.
float sceneTime(float t){
 return t;
}
float4 splashPoint(device const float4*paths,float t,int j){
 float event=32.+.47*float(j%2)+1.65*float(j/2);
 float2 center=pose(paths,event,10+j%2).xz;
 return float4(center,sceneTime(t)-sceneTime(event),float(j/2));
}
float3 rotateFish(float3 p,float a,float b){
 float x=p.x*cos(b)-p.y*sin(b);
 return float3(x*cos(a)-p.z*sin(a),p.x*sin(b)+p.y*cos(b),x*sin(a)+p.z*cos(a));
}
float3 detailPose(float3 p,uint k,float t,uint id,device const float4*paths,thread float3 &normal){
 if(k==71)return bird(p,40,t,paths);
 if(k<=73){
  int j=int(k)-62;
  float4 q=pose(paths,t,j);
  float4 move=pose(paths+1,t,j);
  float f=clamp(.44-p.x/.68,0.,1.08);
  float beat=move.z-5.7*f;
  // Bend the trunk before the tail. Orient the scale normals to the curved spine.
  float tip=max(0.,f-.75);
  float sweep=.084*f*f*sin(beat)+.057*tip*sin(beat-.82);
  float slope=-.084/.68*(2.*f*sin(beat)-5.7*f*f*cos(beat));
  normal.x+=.98*p.x*move.y*normal.y-slope*normal.z;
  normal=rotateFish(normalize(normal),q.w,move.x);
  p.y+=move.y*(.035-.48*p.x*p.x)+.028*tip*sin(beat-1.26);
  p.y+=.019*sin(move.z+.55)*smoothstep(.081,.15,abs(p.z));
  p.z+=sweep;
  return q.xyz+rotateFish(p,q.w,move.x);
 }
 float4 e=splashPoint(paths,t,int(k)-74);
 float age=e.z+.037-.084*p.x;
 float a=p.z*6.283185;
 float v=(1.12+2.42*p.y)*(.75+.25*e.w);
 if(age<0.||age>v/4.905)return float3(0,-100,0);
 float2 pos=e.xy+float2(cos(a),sin(a))*(.048+age*(.25+1.45*p.x));
 float3 drop=float3(pos.x,.244+age*(v-4.905*age),pos.y);
 float ang=float(id%3)*2.094395+p.y*3.;
 float r=(.005+.008*p.z)*(.97-.59*age);
 return drop+float3(cos(ang),sin(ang)*1.68,0)*r;
}


vertex Vary project(uint copyID [[instance_id]],uint id [[vertex_id]],device const packed_float3*xyz [[buffer(0)]],device const Surface*surf [[buffer(1)]],constant Camera&c [[buffer(2)]],device const Instance*grove [[buffer(3)]],device const float4*gust [[buffer(4)]],device const float*aux [[buffer(5)]],device const float4*paths [[buffer(6)]],device const float4x4*bones [[buffer(7)]]){
 Surface a=surf[id/3];uint k=a.rgbk.w;float3 p=xyz[id];float t=sceneTime(c.par.x);
 float3 extraNormal=(float3(a.normal.xyz)-128.)/127.;
 if(a.normal.w>0 && k<30){
    float idx=clamp(c.par.x*30.,0.,2999.999);
    uint base=uint(idx)*19+a.normal.w-1;
    float4x4 bone=bones[base]*(1.-fract(idx))+bones[base+19]*fract(idx);
    p=(bone*float4(p,1.)).xyz;
    extraNormal=normalize((bone*float4(extraNormal,0.)).xyz);
    if(c.lens.w==-29.)p.y=-1.46-p.y;
 }
 float tone=1.;
 float2 plumage=float2(-3.);
 if((k>=40&&k<=42&&c.lens.w==4.)||(k>=71&&k<=73)){
    extraNormal=float3(aux[id*5],aux[id*5+1],aux[id*5+2]);plumage=float2(aux[id*5+3],aux[id*5+4]);
    if(length_squared(extraNormal)<.01)extraNormal=float3(0.,1.,0.);
 }
 if(copyID>0&&k<30){
   Instance tr=grove[copyID];
   tone=tr.pos.w*(.838+.155*smoothstep(1.,9.,p.y)+.081*saturate(length(p.xz)*.4));
   extraNormal=transform(extraNormal,tr.rot)/tr.rot.z;
   p=transform(p,tr.rot)+tr.pos.xyz;
 }
 float fi=clamp(min(t,360.f-t)*7.45f,0.f,1343.999f);int g=int(fi);
 float4 pulse=mix(gust[g],gust[g+1],fract(fi));
 float2 flow=wind+float2(.57,.82)*(.12*pulse.z);
 if(k>=90&&k<=92){
    float i=float(k-90),x=-79.+(i-1.)*2.7, y=-151.-(i-1.)*1.78;
    float u=x-p.x,b=p.y-18.6,q=t*3.14159265;
    float wave=3.62*u-3.*q+.68*b+.35*i+.32*sin(2.*q);
    float bend=.101*sin(wave)+.046*sin(1.6*wave+q*1.8-.74*b)+.145*cos(q+.6*i);
    float drag=u*bend;
    p.xz=float2(x-.907*u-.4*drag,p.z-.4*u+.907*drag);
    p.y+=u*(-.099+.056*sin(2.62*u-2.*q+b));
    float slope=bend+u*(.36562*cos(wave)+.2664*cos(1.6*wave+q*1.8-.74*b));
    extraNormal=normalize(float3(-.4+.907*slope,.07*sin(wave),.907+.4*slope));
    k=11;
 }
 if(k>=15&&k<=21&&k!=20){
  if((k==17||k==19)&&p.x>140&&p.x<185&&p.z>401&&p.z<456){
    float tip=1.-smoothstep(.64,7.8,p.y);
    float phase=.38*p.x-.17*p.z+1.68*t+.42*p.y;
    p.xz+=tip*float2(.53*sin(phase)+.235*sin(.63*phase+.37*t),.26*sin(phase-.83));
    p.y+=tip*.046*(1.-cos(2.*phase));
  }
  float amp=k==17?.078:k==19?.035:k==18?.015:k==21?.055:.046;
  float drag=saturate((p.y-.25)*.29);float wave=dot(p.xz,-wind*.67)+t*1.48+.57*pulse.y;
  amp*=.96+.24*pulse.x+.22*sin(.76*t+dot(p.xz,wind)*.19);
  if(k==18)drag=smoothstep(.046,.175,p.y);
  p.xz+=flow*amp*drag*(sin(wave+.42*p.y)+.32*sin(2.1*wave+.58*p.x+.53*pulse.w));
  p.y+=amp*.24*drag*sin(t*2.7+p.z*2.3);
  float tremor=t*5.33+p.y*3.41+p.x*4.03+p.z*2.92;
  p.xz+=amp*.128*drag*float2(sin(tremor),sin(tremor+.943));
  extraNormal=normalize(extraNormal+.114*drag*float3(sin(tremor),cos(tremor),sin(tremor*1.73)));
 
 }
 if(k>=40&&k<70){
    uint slot=(k-40)/3;float q=float(copyID);
    float phaseShift=(.091+.019*slot)*q;
    float3 at=bird(p,k,c.par.x,paths,phaseShift*18.85);
    if(c.lens.w==4.)extraNormal=normalize(bird(p+.00072*extraNormal,k,c.par.x,paths)-at);
    p=at;
    if(copyID>0){
      float seed=hash(float2(float(slot),q));
      float w=sin(phaseShift*11.+t*1.8+q);
      if(c.lens.w==6.)p+=float3(-6.4*q-1.35*seed,2.9*q+seed*2.5+.308*w,3.6*q+2.82*seed);
      else p+=float3(-5.4*q+2.*seed,.28*q+1.1*seed+.37*w,2.6*(q==1.?-1.:1.)+.7*w);
    }
 }

 if(k>=71&&k<=73)p=detailPose(p,k,c.par.x,id,paths,extraNormal);
 if(k>=74&&k<78)p=float3(0,-150.,0);
 float2 drop=0;float seedPetal=0.;float3 petalN=float3(0,1,0);
 if(k==72||k==73){
  float3 original=xyz[id];
  drop=float2(.44-original.x/.68,5.*float(a.normal.w)+atan2(abs(original.z),original.y-.004));
 }
 if(k>=40&&k<=42)drop=plumage;
 if(k>=78&&k<90){
    float3 seed=p;
    if(k==78){
      // A short burst from each side. Gravity shapes the arc. Film tears into beads.
      float ht=seed.z;float side=fmod(ht,2.)>.5?1.:-1.;
      float T=c.par.x-31.843-.065*sin(ht*7.);
      float u=clamp(T/1.928,0.,1.);
      float b=saturate((T-.93)/1.928);
      float v=mix(b,u,seed.x);float tau=T-1.928*v;
      float spread=.04+.038*floor(ht*.5);
      float x=1.354+spread*cos(ht*3.37+tau*6.1);
      float h=1.169+.071*side+spread*(sin(ht*3.8+tau*4.52)+.44*sin(ht*4.8+tau*12.31));
      float3 center=float3(158.+side*x*(1.-2.*v),.246+4.*h*v*(1.-v),416.36+spread*(1.68*cos(ht*8.+tau*5.7)+.27*sin(v*27.+ht)));
      float3 y=normalize(float3(4.*h*(1.-2.*v),2.*x*side,0));
      float phi=seed.y*6.283185;
      float radius=(.0079-.00047*ht)*(.43+.36*sin(tau*31.+ht*2.13)+.6*noise(float2(tau*14.,ht)));
      radius*=smoothstep(.02,.34,tau)*(1.-smoothstep( .54,.93,tau))*(.43+.55*abs(1.-2.*v));
      p=center+(y*sin(phi)+float3(0,0,cos(phi)))*radius;
      drop=float2(tau*9.,seed.z+.36*seed.y);
    }else if(k==79){
      int j=int(p.z);float4 e=splashPoint(paths,c.par.x,j);
      float dt=e.z+.032;float angle=p.x*6.283185;
      float lobes=.35+.65*pow(saturate(.5+.5*sin(9.*angle+float(j)*2.39+1.21*sin(5.*angle))),1.4);
      lobes=.73*lobes+.27*noise(float2(p.x*26.9,j));
      float energy=(2.12+1.06*lobes+.351*sin(angle*5.))*(.825+.175*e.w);
      float age=clamp(dt,0.,.68);
      float h=max(0.,age*(energy-5.2*age));
      float rim=p.y;
      float width=.067+(.514+.33*lobes)*age+pow(rim,2.3)*(.061+.247*age);
      width+=sin(angle*24.+age*14.)*.013*rim+.035*rim*sin(angle*7.+j+age*9.);
      angle+=rim*(.024*sin(17.*angle)+.081*sin(5.*angle+.45*j));
      float2 q=e.xy+float2(cos(angle),sin(angle))*width;
      q.x+=.226*age*(j%2==0?1.:-1.);
      p=float3(q.x,.227+h*rim*(.63+.37*lobes),q.y);
      drop=float2(seed.x*30.,rim*4.);
    }else{
      int j=int(a.normal.w);
      float age=0.;float3 origin;float3 velocity;
      if(k==80){
        float4 e=splashPoint(paths,c.par.x,j);age=e.z+.05-.112*seed.x;
        float theta=6.283185*seed.z;
        float2 nr=float2(sin(theta),cos(theta));
        origin=float3(e.x+nr.x*.061,.249,e.y+nr.y*.061);
        velocity=float3(nr.x,0,nr.y)*(.24+seed.x*1.596)+float3(.334*(j%2==0?1.:-1.),(1.37+2.22*seed.y)*(.85+.15*e.w),0);
      }else{
        float born=32.+.47*float(j)+1.51*pow(seed.x,1.85);
        age=t-sceneTime(born);float4 path=pose(paths,born,10+j);
        float4 move=pose(paths+1,born,10+j);
        origin=path.xyz+rotateFish(float3(.218-.558*seed.y,-.061+.039*sin(seed.z*35.),.15*(seed.z-.5)),path.w,move.x);
        velocity=float3((j==0?1.:-1.)*(.51+seed.z*1.62),.76-1.96*seed.x,.74*sin(seed.y*30.));
      }
      p=origin+age*(velocity-float3(0,4.905*age,0));
      if(age<0.||p.y<.238)p.y=-156.;
      drop=id%3==0?float2(-1.74,-1):id%3==1?float2(1.74,-1):float2(0,2.02);
      float rad=(k==81?.0036:.0062)*(.28+1.32*pow(seed.z,2.))*(1.-.36*age);
      p+=rad*(c.r*drop.x+c.u*drop.y*(1.13+.16*abs(velocity.y-9.81*age)));
    }
 }
 if(k==30||k==31){
  // Triangles store launch origin, independent phase and tile index in metadata.
  float phase=a.normal.x/255.;float phi=a.normal.y*.02464;float seed=a.normal.z/255.;
  if(k==30){
   // Six facets share a point on a blossom in the Dongliang Avenue grove.
   float layer=float(copyID/2u);
   float2 code=float2(float((id/3u+6u-uint(a.normal.w))/6u),layer);
   float h1=hash(code),h2=hash(code+float2(713,138));
   phase=fract(phase+layer*.618+1.73*h1);
   phi+=layer*1.618;
   seed=fract(seed+h2);
   seedPetal=saturate(.57*h2+.43*hash(floor(p.xz*float2(.16,.4))));
   float gust=1.24*exp(-.48*(t-35.9)*(t-35.9));
   if(layer>.5){
     p.x+=5.*(h2-.5);
     p.y+=2.8*h1;
     p.z=mix(p.z,p.z+8.5*(h1-.5),.87);
   }
   float speed=.437+.713*seed;
   float span=p.y/speed+1.7+1.6*seed,age=fract(phase+t/span)*span;
   float u=age-.51*(1-exp(-age*1.96));
   float ground=.133+.01*h1,remain=p.y-ground-speed*u;
   float aloft=smoothstep(.0,.65,remain),drift=min(u,(p.y-ground)/speed);
   float oscill=sin(drift*2+phi)-sin(phi);
   float turn=drift*(1.36+.65*seed)+p.x*.45+phi*.28;
   float swell=aloft*smoothstep(.0,1.7,age);
   p.xz+=wind*(1.55*drift+.46*oscill)+float2(.57,.82)*(.58*oscill+.10*pulse.z*swell);
   p.xz+=swell*gust*float2(-1.68+.91*cos(turn),1.88*sin(turn)+.65*sin(p.x*.38+t));
   p.y=ground+max(0.,remain+.16*(sin(phi+age*3)-sin(phi))*aloft+gust*swell*(.77+.68*cos(turn)));
   float spin=phi+drift*(1.38+seed*2.9)+.42*sin(phi+age*3.71);
   float tilt=aloft*(1.27*sin(phi+drift*3.74)+.3*pulse.w);
   float3 axis=float3(cos(spin),0,sin(spin)),crossAxis=float3(-sin(spin)*cos(tilt),sin(tilt),cos(spin)*cos(tilt));
   petalN=cross(crossAxis,axis);
   // Paired fans share a curved profile and a small cleft at the outer end.
   float angle=(float(a.normal.w)+float(id%3)-1.)*.52359878+float(copyID%2u)*3.14159265;
   float2 rim=float2(cos(angle),sin(angle));
   rim.x+=.119*pow(abs(rim.y),.41)-.184*pow(max(rim.x,0.),23.);
   rim.y*=.702*(1.+.274*rim.x)+.055*sin(spin);
   drop=id%3==0?float2(0.):rim;
   float curl=.227*drop.x*drop.x+.314*drop.y*drop.y+.123*drop.x*drop.y+.067*drop.y*sin(2.12*spin);
   p+=(axis*drop.x+crossAxis*drop.y+petalN*curl)*(.014+.012*seed)*(.858+.61*h2)*smoothstep(.48,1.44,distance(p,c.eye))*smoothstep(0.,.49,span-age)*smoothstep(0.,.2,age);
   petalN=normalize(petalN-axis*.41*drop.x-crossAxis*.54*drop.y);
  }else{
   bool gate=p.x<160.;
   float age=fract(t*(.91+.23*seed)+phase),r=age*(1.27+.71*seed);
   if(gate){
     float dt=c.par.x-31.887;
     float2 key=float2(float(id/3u),390.);
     float emit=pow(phase,1.37)*1.56+.032*(hash(key)-.5);
     phi+=.39*hash(key+93.);
     seed=fract(seed+hash(key+149.));
     float lift=1.-.46*smoothstep(.68,1.56,emit);
     float u=(dt-emit)/((1.74+.33*seed)*lift);
     float side=a.normal.w>127?1.:-1.;
     float spread=pow(seed,2.8);
     float h=1.182+.064*side+.051*cos(15.*emit)+(.056+.413*spread)*sin(phi+.7);
     float x=1.378-.073*emit+(.036+.28*spread)*sin(phi);
     h*=lift*lift;
     float Z=416.38+(.087+.34*spread)*cos(phi+1.2*emit);
     p=float3(158.+side*x*(1.-2.*u),.248+4.*h*u*(1.-u),Z);
     age=u;
     if(u<0.||u>1.)p.y=-100.;
   }else{
   float2 dir=float2(cos(phi),sin(phi));p.xz+=dir*r+wind*age*age*.13;
   p.y+=4*age*(1-age)*(.71+.53*seed);
   }
   // The support triangle fully encloses the projected droplet.
   drop=id%3==0?float2(-1.74,-1):id%3==1?float2(1.74,-1):float2(0,2.02);
   float2 size=float2(.66,1.26+abs(age-.5)*2.79)*(.004+seed*.0068);
   if(gate){
     size=float2(.00384,.00246)*(.26+1.64*hash(float2(float(id/3u),172.)));
     float2 d=normalize(float2(a.normal.w>127?-1.:1.,1.87*(1.-2.*age)));
     p+=(d.x*c.r+d.y*c.u)*drop.x*size.x*1.77+(d.y*c.r-d.x*c.u)*drop.y*size.y;
   }else p+=c.r*drop.x*size.x+c.u*(drop.y+.59)*size.y;
  }
 }
 float3 v=p-c.eye;float z=dot(v,c.f);
 Vary o;o.clip=float4(dot(v,c.r)*c.par.y,dot(v,c.u)*c.par.y*1.77777778,.11,z);
 o.clip.xy+=z*c.jitter;
 o.drop=drop;o.world=p;o.n=extraNormal;
 if(k==30)o.n=petalN;
 o.col=tone*float3(a.rgbk.xyz)/255.;if(k==30)o.col=mix(float3(1.,.924,.947),float3(1.,.567,.681),smoothstep(.18,.89,seedPetal))*.948;o.k=k;return o;
}
// At each cut trace a low frequency, coloured sky-visibility field through the campus mesh.
// The upper hemisphere contributes diffuse sky and a first diffuse return from nearby surfaces.
float3 probeSpan(float4 area){
 return float3(float2(clamp(area.z,96.,208.)),42.);
}
kernel void skyField(primitive_acceleration_structure scene [[buffer(0)]], device const Surface*surf [[buffer(1)]],
 constant float4&area [[buffer(2)]], texture3d<half,access::write> vol [[texture(0)]],texture2d<float> env [[texture(1)]],uint3 id [[thread_position_in_grid]]){
 float3 uv=(float3(id)+.5)/float3(vol.get_width(),vol.get_height(),vol.get_depth());
 float3 loc=float3(area.xy,area.w)+(uv-float3(.5,.5,0))*probeSpan(area);
 float3 p=loc.xzy;
 intersector<triangle_data> tracer;
 tracer.assume_geometry_type(geometry_type::triangle);tracer.force_opacity(forced_opacity::opaque);
 constexpr sampler sp(coord::normalized,s_address::repeat,t_address::clamp_to_edge,filter::linear,mip_filter::linear);
 float3 irradiance=0.;
 float rotation=.29*hash(float2(id.xy)+float(id.z)*256.);
 for(int j=0;j<48;j++){
   float height=(float(j)+.5)/48.;
   float az=rotation+float(j)*2.3999632;
   float radius=sqrt(1.-height*height);
   float3 d=float3(cos(az)*radius,height,sin(az)*radius);
   auto hit=tracer.intersect(ray(p,d,.085,53.),scene);
   float3 envLight=min(float3(1.04),env.sample(sp,envUV(d),level(4.35)).rgb);
   float3 incoming=envLight;
   if(hit.type==intersection_type::triangle){
     Surface s=surf[hit.primitive_id];uint k=s.rgbk.w;
     float3 pigment=float3(s.rgbk.xyz)/255.;
     float3 n=normalize(float3(s.normal.xyz)-128.);
     if(dot(d,n)>0.)n=-n;
     float3 q=p+d*hit.distance+n*.036;
     bool leaf=k==15||k==17||k==16;
     float3 bounce=.207*float3(.82,.92,1.08);
     float nd=leaf?.32+.33*abs(dot(n,sun)):saturate(dot(n,sun));
     if(nd>.018){
       auto test=tracer.intersect(ray(q,sun,.038,81.),scene);
       if(test.type==intersection_type::none)bounce+=nd*float3(1.7965,1.5210,1.2003);
     }
     float3 indirect=pigment*pigment*bounce;
     if(leaf)indirect+=envLight*.20;
     incoming=mix(indirect,envLight,.53*smoothstep(5.,53.,hit.distance));
   }
   irradiance+=incoming*(.58+.84*height);
 }
 vol.write(half4(half3(irradiance/48.),1.h),id);
}
float3 skyAccess(float3 p,float3 n,float4 area,texture3d<float> vol){
 constexpr sampler smoothField(coord::normalized,address::clamp_to_edge,filter::linear);
 float3 dim=probeSpan(area);
 float3 x=(p+.54*n).xzy;
 float3 f=(x-float3(area.xy,area.w))/dim+float3(.5,.5,0.);
 float edge=smoothstep(.39,.5,max(abs(f.x-.5),abs(f.y-.5)))+smoothstep(.86,1.,f.z);
 float3 a=clamp(vol.sample(smoothField,f).rgb*float3(3.41,2.95,2.42),.035,1.44);
 return mix(a,float3(.862),saturate(edge));
}
float3 illum(float3 albedo,float3 n,float sunlit,float wrap,float3 access=float3(.88)){
 float side=saturate(n.y*.5+.5);
 float3 amb=mix(float3(0.1551,0.1408,0.1124),float3(0.3497,0.4398,0.5440),side);
 amb*=mix(float3(.19),float3(1.15),access);
 float a=dot(n,sun);
 float nd=mix(saturate(a),.58+.36*abs(a),wrap);
 float3 e=amb+sunlit*nd*float3(2.0284,1.7431,1.3870);
 return albedo*sqrt(e);
}
float3 rayColour(float3 p,float3 dir,float t,primitive_acceleration_structure scene,device const Surface*surf,depth2d<float> sm,depth2d<float> nearMap,float4 area,texture2d<float> clouds){
 ray r(p,dir,.062,950.0);
 intersector<triangle_data> trace;trace.assume_geometry_type(geometry_type::triangle);trace.force_opacity(forced_opacity::opaque);
 auto hit=trace.intersect(r,scene);
 if(hit.type==intersection_type::none)return sky(dir,t,clouds);
 Surface h=surf[hit.primitive_id];float3 a=float3(h.rgbk.rgb)/255.;
 float3 n=(float3(h.normal.xyz)-128.)/127.;if(dot(n,dir)>0)n=-n;
 float3 point=p+dir*hit.distance;float l=visibility(point,n,sm,nearMap,area);
 return mix(illum(a,n,l,(h.rgbk.w>=15&&h.rgbk.w<20)?.86:0.),float3(.77,.84,.88),1.-exp(-.00162*hit.distance));
}
float ring(float2 p,float2 center,float t){
 float r=length(p-center);return sin(r*35.-5.8*t)*exp(-2.14*r);
}
float joints(float2 uv,float width){
 float2 f=abs(fract(uv-.5)-.5);return 1.-smoothstep(0.,width,min(f.x,f.y));
}
// Only the last batch needs coverage clipping. Keep depth rejection for all other meshes.
fragment float4 spray(Vary i [[stage_in]],constant Camera&c [[buffer(1)]],texture2d<float> clouds [[texture(3)]]){
 float3 view=normalize(i.world-c.eye);
 float3 N;float alpha=.64;
 float t=c.par.x;
 if(i.k==78||i.k==79){
   N=normalize(cross(dfdx(i.world),dfdy(i.world)));
   float fissure=noise(i.drop*float2(3.4,6.7));
   if(i.k==79){
     alpha=.31+.52*smoothstep(2.4,4.,i.drop.y);
     if(fissure<.468*smoothstep(.6,4.,i.drop.y))discard_fragment();
   }else{
     alpha=.36;
     if(fissure<.465)discard_fragment();
   }
   N=normalize(N+.21*float3(fissure-.5,noise(i.drop*5.38)-.5,noise(i.drop*3.3+1.53)-.5));
 }else{
   float r2=dot(i.drop,i.drop);if(r2>1.)discard_fragment();
   N=normalize(i.drop.x*c.r+i.drop.y*c.u-sqrt(1.-r2)*view);
   alpha=(i.k==31?.306:.45)+.431*r2;
 }
 if(dot(view,N)>0.)N=-N;
 float3 reflected=reflect(view,N);
 float facing=saturate(-dot(view,N));
 float fresnel=.021+.979*pow(1.-facing,4.7);
 float3 light=sky(reflected,t,clouds);
 float3 spec=mix(float3(.18,.328,.264),min(float3(1.42),light),smoothstep(-.29,.38,reflected.y));
 float3 water=mix(float3(.175,.291,.259),float3(.786,.924,.954),smoothstep(-.72,.61,N.y));
 float shine=pow(saturate(dot(reflected,sun)),48.);
 float3 col=mix(water,spec,.38+.59*fresnel);
 col+=float3(1.,.925,.777)*(shine*2.06+.16*fresnel+.082);
 return float4(col,min(.989,alpha+.27*fresnel+.16*shine));
}
fragment float4 reflectedBoat(Vary i [[stage_in]]){
 if(i.world.y>-.728)discard_fragment();
 return float4(i.col*(.68+.36*max(0.,dot(i.n,sun))),1.);
}
fragment float4 shade(texture2d<float> mirror [[texture(5)]],device const float4*paths [[buffer(5)]],Vary i [[stage_in]],device const Surface*surf [[buffer(0)]],constant Camera&c [[buffer(1)]],primitive_acceleration_structure scene [[buffer(2)]],device const float4*gust [[buffer(3)]],depth2d<float> sm [[texture(0)]],depth2d<float> nearMap [[texture(1)]],texture2d_array<float> pbr [[texture(2)]],texture2d<float> clouds [[texture(3)]],texture3d<float> vol [[texture(4)]]) {
 float3 p=i.world,n=i.n,a=i.col;uint k=i.k;
 float dist=length(p-c.eye);float3 dir=(p-c.eye)/dist;
 bool lakeBoatCoord=(p.y<2.6&&p.z>75.&&p.z<125.) ||
     (p.z<2.6&&p.y>75.&&p.y<125.);
 bool boatSilhouette=(c.lens.w==43.||c.lens.w==29.) &&
     p.x>-260.&&p.x<-170.&&lakeBoatCoord&&
     k!=2&&k!=4&&k!=6&&k!=24&&k!=25&&k!=28;
 if(boatSilhouette){
   float rim=pow(saturate(dot(reflect(dir,n),sun)),10.);
   return float4(float3(.012,.016,.021)+float3(.14,.047,.012)*rim,1.);
 }
 if(k>=32&&k<=34)n=normalize(n);
 if(dot(dir,n)>0)n=-n;
 float t=sceneTime(c.par.x);
 if(c.lens.w==55.||c.lens.w==51.){
    // Dusk court lighting with warm ceiling fixtures and pools of light across the mats.
    float edge=smoothstep(0.,1.3,min(abs(p.x-179.),abs(p.z-666.)));
    float duskCourt=c.lens.w==51.?1.:0.;
    float lit=(.77+.16*max(0.,n.y)+.06*max(0.,n.z)+.13*smoothstep(647.,664.,p.z))*(1.-.28*duskCourt);
    float fixture=.22*duskCourt*(.55+.45*cos(.34*p.x)*cos(.18*p.z));
    float beam=.5+.5*cos(.79*p.x);
    float bounce=.82+.18*edge;
    float3 albedo=a*(lit+.045*beam+fixture)*bounce;
    if(k==12)return float4(float3(1.19,1.175,1.09)*(.87+.22*beam),1.);
    if(p.y<5.16&&p.y>5.05&&n.y>.92){
      float strip=fract(p.z*7.1+.2);
      float floorNoise=a.r>a.g?.052:.014;
      albedo*=1.+floorNoise*(noise(p.xz*float2(1.7,21.))-.58-smoothstep(.94,.99,strip));
      float3 r=reflect(dir,n);
      float height=(665.68-p.z)*r.y/max(.001,r.z);
      float xhit=p.x+(665.68-p.z)*r.x/max(.001,r.z);
      albedo+=float3(.093,.113,.118)*(.81+.19*cos(xhit*2.56))*smoothstep(.1,1.2,height)*(1.-smoothstep(5.,9.,height))*(1.-pow(abs(dir.y),.68));
    }
    return float4(mix(albedo,float3(.95,.97,.98),min(.1,dist*.0019)),1);
 }
 if(k==31)n=float3(0,1,0);
 float3 access=skyAccess(p,n,c.area,vol);
 float3 receiver=p;
 // Flow over pavement under the two avenues. Leave architectural shadow edges fixed.
 if(p.y<.29&&((abs(p.x)<8.2&&p.z>9&&p.z<125)||(p.x<-20&&p.x>-420&&abs(p.z-426.)<8.))){
  float fi=clamp(min(t,360.f-t)*7.45f,0.f,1343.999f);int g=int(fi);
  float4 gusts=mix(gust[g],gust[g+1],fract(fi));
  float phase=dot(p.xz,-wind*.67)+t*1.48+.57*gusts.y;
  receiver.xz-=wind*.115*(.96+.24*gusts.x+.22*sin(.76*t+dot(p.xz,wind)*.19))*(sin(phase+3.15)+.32*sin(2.1*phase+.58*p.x+.53*gusts.w));
 }
 float l=visibility(receiver,n,sm,nearMap,c.area);
 // Keep sun direction fixed across the two adjacent cuts. The dorm's deep eaves
 // receive less sky bounce than the brick piers of the teaching block.
 if(abs(p.x+155.)<8.41&&p.z>620.15&&p.z<623.&&abs(n.y)<.72&&k!=4){
  float top=1.-smoothstep(.0,1.67,abs(p.y-14.93));
  float bay=(1.-smoothstep(4.7,4.93,abs(p.x+155.)))*(1.-smoothstep(0.,1.12,abs(p.y-11.17)));
  float foot=(1.-smoothstep(3.79,4.31,p.y))*(1.-smoothstep(4.65,5.13,abs(p.x+155.)));
  a*=1.-(.17*top+.124*bay+.198*foot)*(1.-l);
 }
 float cloudShadow=noise(p.xz*.022+float2(.058,-.041)*t+float2(16.,5.));
 l*=.82+.18*smoothstep(.12,.68,cloudShadow);
 float2 uv=abs(n.y)>.64?p.xz:float2(dot(p.xz,float2(n.z,-n.x)),p.y);
 float close=saturate(1.-dist*.006);
 float footprint=max(length(dfdx(p)),length(dfdy(p)));
 float fine=1.-smoothstep(.007,.026,footprint);
 float mid=1.-smoothstep(.025,.094,footprint);
 float wrap=0,gloss=0;
 if(k==22||k==13||k==35||k==36||k==14||k==25||k==0||k==7||k==1||k==2||k==24||k==3){
    constexpr sampler tile(coord::normalized,address::repeat,filter::linear,mip_filter::linear,max_anisotropy(4));
    uint layer=k==14?(p.x< -36&&abs(p.z-426.)<18.?2:1):k==25?3:k==35?5:k==2?6:k==13||k==22?4:k==7||k==1||k==0?0:7;
    float scale=k==14?2.15:k==25?4.5:k==35?6.1:k==2?5.7:k==22?1.69:k==13?1.35:2.93;
    float2 st=uv/scale;
    if(k==14)st=float2(p.x*.59+p.z*.23,p.y*.38);
    if(k==35)st=float2((p.x+.73*p.z)/7.64,p.y/5.11);
    float4 data=pbr.sample(tile,st,layer);
    float2 slope=2.*data.gb-1.;
    float3 tangent=abs(n.y)>.64?float3(1.,0.,0.):normalize(float3(n.z,0.,-n.x));
    float3 bitan=abs(n.y)>.64?float3(0.,0.,1.):float3(0,1,0);
    float rough=data.w;
    n=normalize(n+(slope.x*tangent+slope.y*bitan)*(k==14?.85:k==35?.029:.29));
    a*=1.+(data.x-.5)*(k==35?.041:k==14?1.23:.81);
    if(k==35||k==22||k==1||k==0){
      float drain=noise(uv*float2(12.,.71))*.5+noise(uv*float2(23.,.39))*.25+.25*noise(uv*float2(54.,.8));
      a*=1.-(.073+.148*saturate(1.-p.y*.52))*smoothstep(.53,.79,drain);
      a*=.959+.078*noise(uv*1.24);
    }
    gloss=.12*(1.-rough);
 }
 if(k==5||k==26||k==27){
  float2 bay=uv/float2(2.75,3.56);float2 f=fract(bay);float seed=hash(bay);
  if(f.y>.248&&f.y<.84&&f.x>.082&&f.x<.92&&abs(f.x-.5)>.016&&abs(f.y-.69)>.014){
   k=4;a=float3(.29,.368,.418)*(.76+.48*seed);
  }else{
   a*=.88+.12*smoothstep(0.,.09,f.y);
   if(k==26)a*=.78+.3*hash(floor(p.xz*.016));
  }
 }
 if(k==28){a*=.75+.32*noise(uv*.018)+.16*noise(uv*.116);}
 else if(k==2){
  float patch=fbm(uv*.157);float grain=mix(.5,noise(uv*8),1.-smoothstep(.055,.18,footprint));
  float3 lawnPigment=a;
  a=mix(float3(.252,.343,.176),float3(.569,.617,.315),patch)*(.84+.286*grain);
  a*=1.-.18*(1.-l);a+=float3(.055,.028,.012)*smoothstep(.53,.67,noise(uv*.23));
  if(p.y>.397 && p.y<.416 && p.x<-92.){
   a=mix(a,lawnPigment,.75)*(.945+.11*noise(uv*2.1));
  }else{
   float gust=.5+.5*sin(dot(p.xz,wind)*1.8+t*2.4+3.7*noise(p.xz*.44));
   float blades=noise(p.xz*float2(42.,17.)+float2(gust*.56,0.));
   a*=float3(.93,1.048,.89)*(.965+.070*gust+.32*close*(blades-.5))*(.957+.091*noise(p.xz*.37+wind*t*1.22));
  }
  a*=1+close*(hash(uv*61)-.5)*.18;
 }else if(k==6){
  float2 pos=p.xz;float2 f=pos-float2(161.8,419.45);float r=length(f);
  float fi=clamp(min(t,360.f-t)*7.45f,0.f,1343.999f);int g=int(fi);
  float4 breeze=mix(gust[g],gust[g+1],fract(fi));
  float2 w=float2(dot(pos,wind)-.045*breeze.y,dot(pos,float2(.57,.82))+.022*breeze.z);
  float d1=noise(w*float2(5.7,1.08)-float2(t*.88,0))-.5;
  float d2=noise(w*float2(11.,4.42)-float2(t*1.71,-.21*t))-.5;
  d1*=1.+.20*breeze.x;d2*=1.+.22*breeze.w;
  float wake=sin(26*r-7*t)*exp(-abs(r-1.61)*.99);
  wake+=ring(pos,float2(160,424.35),t)+ring(pos,float2(162.4,425.6),t)+ring(pos,float2(157.6,425.6),t)+ring(pos,float2(165.05,428.91),t)+ring(pos,float2(167.4,431.9),t);
  // Advected surface waves and the narrow trailing ripples behind each koi.
  float2 stream=pos-float2(.26,.12)*t;
  float curl=.7*noise(stream*.94+t*.09)+.3*noise(stream*3.8-t*.17);
  float waveA=dot(stream,float2(5.,-9.))+curl*6.;
  float waveB=dot(stream,float2(8.,4.))-1.4*t+curl*3.;
  d1+=.31*sin(waveA)+.14*sin(waveB);
  d2+=.23*cos(waveB)+.17*cos(1.8*waveA);
  if(distance(pos,float2(158,415.55))<3.9){
   for(int j=0;j<6;j++){
    float phase=float(j)*1.04719755+.099*sin(2.14*float(j)),rate=.405+.069*cos(phase*2.4);
    float th=phase+rate*(t-33.);
    float2 radii=float2(1.22+.363*sin(phase+.77),.955+.224*cos(phase+.33));
    float2 center=float2(157.96+.152*cos(phase)+.06*sin(t+phase),415.53+.18*sin(phase)+.037*cos(t+phase))+radii*float2(cos(th),sin(th));
    float2 axis=normalize(rate*radii*float2(-sin(th),cos(th)));
    float2 q=pos-center;float behind=-dot(q,axis);
    float radial=length(q+.18*axis);
    wake+=.32*sin(43.*radial-t*8.+phase)*exp(-4.3*radial)*smoothstep(-.07,.22,behind);
   }
  }
  float foam=0.;float2 splash=0.;
  if(c.lens.w==12.){
   for(int j=0;j<4;j++){
    float4 e=splashPoint(paths,c.par.x,j);
    float2 dq=pos-e.xy;float r0=length(dq),dt=e.z+.055;
    if(dt<0.)continue;
    float s=r0-.10-1.08*dt;
    float crest=exp(-19.*s*s-1.4*dt);
    splash+=dq/max(.001,r0)*crest*(cos(s*37.)+.29*sin(s*81.));
    foam+=crest*(.34+.3*d1)*exp(-2.3*dt)+.47*exp(-14.*r0*r0-5.*dt);
   }
  }
  d1+=3.8*splash.x;d2+=5.6*splash.y;
  float micro=(noise(w*float2(26.,8.)-float2(4.*t,t*.3))-.5)*.56;
  d1+=micro+.22*sin(2.67*waveA-.72*t);
  d2+=.36*micro+.23*sin(2.3*waveB+1.6*t);
  float2 boat=pos-float2(-209.+2.62*(c.par.x-28.),101.);
  float whitewater=0.;
  if(c.lens.w==29.){
   float swell=abs(boat.y)-.34-.24*(2.4-boat.x);
   float hull=smoothstep(-.43,1.,2.58-boat.x)*smoothstep(-12.,-2.,boat.x);
   wake+=hull*2.5*sin(swell*23.2-4.4*t)*exp(-abs(swell)*1.81);
   whitewater=hull*exp(-abs(swell)*7.)*(.5+.5*sin(16.*swell+2.3*d1));
   for(int j=0;j<3;j++){
     for(int side=-1;side<=1;side+=2){
       float age=fract((c.par.x-26.-float(j)*.05-(side>0?0.:.84)+.19)/1.68)*1.68;
       float2 delta=boat-float2(1.74*(1-j)+.84-2.62*age,float(side)*.894);
       float radial=length(delta),dr=radial-.66*age;
       float fade=exp(-2.32*abs(dr)-.72*age);
       wake+=2.9*fade*sin(36.*dr+1.8*d1);
       whitewater+=fade*exp(-9.*abs(dr))+.71*exp(-5.*radial-age*2.);
     }
   }
  }
  float3 wn=normalize(float3(.014*d1+.008*d2+.015*wake,1.,.004*d1+.007*d2+.006*wake));
  float3 raydir=reflect(dir,wn);
  float3 rc=dist<340?rayColour(p+.035*float3(0,1,0),raydir,t,scene,surf,sm,nearMap,c.area,clouds):float3(.48,.63,.72);
  if(c.lens.w==29.){
   constexpr sampler hullS(coord::normalized,address::clamp_to_zero,filter::linear);
   float2 st=i.clip.xy/float2(mirror.get_width(),mirror.get_height());
   float4 hull=mirror.sample(hullS,st+float2(.011*d2+.008*d1,.029*d1+.012*d2+.007*wake));
   rc=mix(rc,hull.rgb,hull.a*.92);
  }
  float fresnel=.127+.724*pow(1.-saturate(-dot(dir,wn)),4.52);
  float3 water=mix(float3(.045,.238,.253),float3(.224,.466,.464),.58*noise(pos*.24)+.35*saturate((abs(pos.x-163.)-6.)*.3))*(.64+.42*l);
  // Refracted view of koi. Advance on elliptical paths with delayed caudal motion.
  if(c.lens.w!=12.&&distance(pos,float2(158,415.55))<4.5){
   float3 under=refract(dir,wn,.751);
   for(int j=0;j<6;j++){
    float k0=float(j),phase=k0*1.04719755+.099*sin(2.14*k0);
    float speed=.405+.069*cos(phase*2.4);
    float th=phase+speed*(t-33.);
    float2 radii=float2(1.22+.363*sin(phase+.77),.955+.224*cos(phase+.33));
    float2 center=float2(157.96+.152*cos(phase)+.06*sin(t+phase),415.53+.18*sin(phase)+.037*cos(t+phase))+radii*float2(cos(th),sin(th));
    float2 axis=normalize(speed*radii*float2(-sin(th),cos(th)));
    float depth=.14+.24*fract(phase+.31)+.042*sin(th*2.);
    float2 rel=pos+under.xz*depth/max(.25,-under.y)-center;
    if(dot(rel,rel)>.42)continue;
    float size=(j==0||j==2)?.68:.55+.12*cos(phase*7.);
    float u=.44-dot(rel,axis)/size;
    float v=dot(rel,float2(-axis.y,axis.x))/size;
    if(u<0.||u>1.1)continue;
    float beat=6.12*t+phase+1.7*sin(1.31*t+phase);
    float wave=sin(beat-5.7*u);
    v-=.124*wave*u*u;
    // Refracted dorsal profile, round head, gill cover and a narrow caudal peduncle.
    float av=abs(v);
    float width=(.052+.066*smoothstep(.03,.262,u)-.102*smoothstep(.295,.794,u))*sqrt(saturate(u*34.));
    float fins=length(float2((u-.336)/.128,(av-.123-.34*(u-.336)-.009*sin(beat))/.073));
    float pelvic=length(float2((u-.55)/.084,(av-.074-.34*(u-.55))/.042));
    float fork=max(av-(.029+.48*(u-.768)),u-.938-.77*av+.02*pow(saturate(av/.155),6.));
    float tails=1.-smoothstep(-.006,.006,fork);
    float mask=max(tails,1.-smoothstep(.87,1.07,min(fins,pelvic)));
    float inside=u<.814?1.-smoothstep(width-.005,width+.005,av):0.;
    if(mask+inside<.001)continue;
    float lit=sqrt(saturate(1.-v*v/max(.0001,width*width)));
    float spots=noise(float2(u*7.+phase,v*9.+k0));
    float3 red=float3(.86,.199,.081),cream=float3(.932,.918,.826);
    float3 skin=mix(red,cream,smoothstep(.385,.52,spots+.086*float(j%2)));
    if(j%3==0)skin=mix(float3(1.,.55,.04),float3(1.,.81,.22),.27+.22*cos(u*7.)+.39*(1.-lit));
    if(j==2){
     float z=u+.022*sin(v*37.+2.)+.011*cos(v*54.+u*15.);
     float saddle=min(abs(z-.13)/.095,min(abs(z-.36)/.127,abs(z-.596)/.088));
     skin=mix(red,cream,smoothstep(.9,1.1,saddle+.31*(1.-lit)));
    }
    if(j%4==1)skin=mix(skin,float3(.098,.116,.13),smoothstep(.61,.68,spots));
    float2 scaleUV=float2(u*42.,v*34.);
    scaleUV.x+=.5*fmod(floor(scaleUV.y),2.);
    float2 sc=fract(scaleUV)-.5;
    float relief=1.-.2*smoothstep(.25,.49,sc.x+.86*sc.y*sc.y)+.135*exp(-22.*dot(sc+.14,sc+.14));
    skin*=mix(1.,relief,smoothstep(.19,.253,u));
    skin*=.59+.43*lit;
    skin+=float3(.2,.208,.175)*pow(saturate(.51+.26*cos(waveA*2.)+.23*cos(waveB*1.4)),5.);
    float gill=abs(u-(.188+.04*sin(25.*av)));
    skin*=1.-.4*(1.-smoothstep(.003,.012,gill))*smoothstep(.018,.07,av);
    float eye=length(float2(u-.092,av-.051));
    if(eye<.023)skin=eye<.014?float3(.045,.049,.05):float3(.86,.58,.215);
    if(length(float2(u-.088,av-.055))<.0045)skin=float3(1.);
    float vein=tails>.5?atan2(v,max(.012,u-.744)):atan2(av-.095,u-.22);
    float3 finTint=mix(cream,red,j%3==0?.44:.11)*(.82+.13*cos(vein*59.));
    water*=1.-.105*exp(-6.*u*u-22.*v*v);
    float3 body=mix(finTint,skin,inside);
    body*=.88+.1*lit+.09*noise(pos*12.+.6*t);
    body=mix(body,water*.73,.135+.39*depth);
    water=mix(water,body,(.943-.61*depth)*max((.453+.088*sin(vein*60.))*mask,inside));
   }
  }
  water+=float3(.036,.057,.044)*pow(saturate(.54+.23*sin(waveA)+.23*cos(waveB)),8.);
  a=sqrt(mix(water*water,min(rc*rc,2.24),fresnel))+.019*wake+.024*d1;
  a+=.029*max(0.,d2)*float3(.6,.97,.9);
  a*=.928+.072*access;
  a+=float3(.034,.043,.046)*(1.-smoothstep(.01,.57,abs(r-1.53+.15*d1)))*noise(pos*18.+t*2.);
  // Wind ripples alternately catch the bright sky and dissolve the reflections.
  float facet=noise(pos*float2(16.,41.)-float2(1.6*t,-.66*t));
  float sparkle=smoothstep(.79,.97,facet+.18*d1+.13*d2);
  a+=float3(1.,.9,.69)*l*(1.25*pow(saturate(dot(raydir,sun)),362.)+
      sparkle*(.066+.41*smoothstep(.085,.49,abs(d1)+.14*abs(wake)))*smoothstep(.16,.66,rc.b));
  if(c.lens.w==29.){
    a*=1.-.46*(1.-smoothstep(.52,1.28,length(boat*float2(.25,1.24))));
    a+=float3(.71,.85,.88)*saturate(whitewater)*(.24+.76*smoothstep(.26,.78,facet));
    a+=float3(1.,.961,.8)*.93*smoothstep(.826,1.04,facet+.19*d1-.09*d2)*smoothstep(.0,.42,abs(d1));
  }
  if(c.lens.w==12.){
   // Traverse reflected fish silhouettes in the moving water normal.
   for(uint j=10;j<=11;j++){
     float4 b=pose(paths,c.par.x,j);float angle=pose(paths+1,c.par.x,j).x;
     float q=(b.z-p.z)/max(.025,raydir.z);float2 hit=(p+q*raydir).xy-b.xy;
     hit.x*=j==10?1.:-1.;
     float2 local=float2(dot(hit,float2(cos(angle),sin(angle))),dot(hit,float2(-sin(angle),cos(angle))));
     float mask=1.-smoothstep(.86,1.17,length(local/float2(.337,.109)));
     float3 coat=j==10?float3(.962,.63,.15):mix(float3(.875,.33,.15),float3(.86,.82,.72),smoothstep(.05,.1,abs(local.x-.06)));
     if(q>0.&&b.y>.24)a=mix(a,coat,mask*fresnel*.73);
   }
  }
  a=mix(a,float3(.857,.928,.913),saturate(foam*(.78+.52*noise(pos*37.+t))));
  l=1;
 }else if(k==4){
  bool tower=abs(p.x+175.)<38.&&abs(p.z-232.)<38.;
  bool dorm=p.x>315.&&p.z>101.;
  bool facade=false,school=false,gate=false,library=false;
  float3 up=float3(0,1,0);
  float3 tangent=abs(n.y)>.9?float3(1,0,0):normalize(float3(-n.z,0,n.x));
  if(tangent.x+tangent.z<0.)tangent=-tangent;
  float2 st=float2(dot(p,tangent),p.y);
  float2 dim=float2(2.75,3.56),offset=0.;
  if(tower){dim=float2(1.25,4.07);offset=float2(13.509,0.);}
  if(school){st.x=p.z;dim=float2(3.454,3.74);offset=float2(179.584,.146);}
  if(facade){st.x=p.x;dim=float2(3.08,3.6);offset=float2(-162.71,.23);}
  if(library){dim=float2(2.43,4.1);offset.y=.18;}
  float2 bay=(st-offset)/dim;
  float2 f=fract(bay);
  float2 id=floor(bay);
  float rand=hash(id+float2(813,235));
  float h=hash(id);
  float2 local=(f-.5)*dim;
  // Slight bow between the mullions. Reflection origins follow each piece of glass.
  float2 cell=(school||facade)?float2(local.x/(school?1.04:.81),local.y/.784):f;
  float2 bend=fract(cell)-.5;
  float2 bow=(.008+.004*h)*bend*(1.-3.65*bend.yx*bend.yx);
  bow*=tower?1.14:.59;
  float2 ripple=float2(noise(st*.67),noise(st*float2(.81,.28)+34.))-.5;
  bow+=ripple*(tower?.009:.0036);
  bow+=float2(h-.5,rand-.5)*.0032;
  float3 normal=normalize(n+bow.x*tangent+bow.y*up);
  float3 rd=reflect(dir,normal);
  float3 distant=mix(float3(.208,.264,.283),float3(.653,.761,.837),smoothstep(-.12,.24,rd.y));
  float3 ref=distant;
  if(dist<290.)ref=mix(rayColour(p+normal*.041,rd,t,scene,surf,sm,nearMap,c.area,clouds),distant,smoothstep(220.,290.,dist));
  float mu=saturate(-dot(normal,dir));
  float F=.042+.958*pow(1.-mu,5.);
  float gl=2.*F/(1.+F);
  // A coated curtain wall has higher reflectance. Recessed timber sashes return much less light.
  gl=mix(gl,.985,tower?.337:library?.184:gate?.089:school?.16:dorm?.053:.083);
  gl*=.895+.142*rand+.043*h;
  if(tower||library){
    float strip=smoothstep(-.017,.019,rd.y);
    ref=mix(ref,float3(.515,.646,.729),.052+.07*strip);
  }
  float2 slope=float2(dot(dir,tangent),dir.y)/max(.18,mu);
  float2 back=local+slope*(tower?3.68:school?4.8:3.12);
  float3 room=mix(float3(.064,.089,.105),float3(.172,.19,.192),rand);
  room+=float3(.056,.051,.041)*smoothstep(.41,1.69,back.y);
  room*=.74+.26*smoothstep(.02,.16,abs(fract((back.x+.86)/2.5)-.522));
  if(gate){
    float3 pass=rayColour(p-normal*.14,dir,t,scene,surf,sm,nearMap,c.area,clouds);
    room=mix(room,pass,.866);
  }else if(dorm){
    // Shade of the roof and balcony falls across the upper transoms. Recessed curtains shift with the view.
    float shade=facade?(.53+.47*smoothstep(0.,1.96,min(abs(p.y-14.92),abs(p.y-11.21)))):1.;
    if(facade&&p.y<3.61)shade=.46;
    float2 q=local+slope*.215;
    float hem=abs(q.x-.166*(rand-.5))+.015*sin(q.y*7.+h*2.);
    float curtain=smoothstep(.041+.93*rand,.061+.93*rand,hem);
    float pleats=sin(42.*q.x+.85*sin(q.x*13.+q.y*.7))+.39*sin(q.x*94.+q.y*.49);
    float3 cloth=mix(float3(.483,.438,.35),float3(.386,.443,.457),h)*(.813+.33*l+.093*pleats);
    float sill=1.-smoothstep(-1.11,-.982,back.y);
    room=mix(room,room*float3(1.45,1.18,.913),sill);
    if(!facade||p.y>3.63||abs(p.x+155.)>4.68)room=mix(room,cloth,curtain*.753);
    room*=shade*(.913+.087*l);
    gl*=.92;
    if(facade&&p.y<3.62&&abs(p.x+155.)<4.6){
      room=float3(.11,.14,.144)*(.755+.27*h);
      gl=.051;
    }
  }else if(school){
    // Interior sidewalls, the head of each opening and occasional half-lowered shades.
    float2 q=local+slope*.226;
    float shadow=.65+.35*smoothstep(-.06,.31,min(1.04-abs(q.x),1.12-q.y));
    float3 inside=mix(float3(.054,.077,.094),float3(.219,.224,.207),h);
    float ceiling=smoothstep(1.37,1.45,back.y);
    float desk=1.-smoothstep(-1.23,-1.05,back.y);
    inside+=float3(.149,.145,.126)*ceiling;
    inside+=float3(.048,.031,.019)*desk;
    float row=abs(fract((back.x+1.12)/3.45)-.5);
    inside+=float3(.171,.185,.196)*(1.-smoothstep(.229,.25,row))*smoothstep(-1.,-.84,back.y)*(1.-smoothstep(.34,.45,back.y));
    float blind=smoothstep(1.24-.89*h,1.26-.89*h,q.y)*(rand>.56?1.:0.);
    float slat=sin(124.*q.y)*(1.-smoothstep(.018,.053,footprint));
    room=mix(inside,float3(.468,.449,.383)*(.835+.117*slat),blind)*shadow*(.78+.22*l);
  }else if(tower||library){
    float2 q=local+slope*.31;
    float slat=1.-smoothstep(.016,.049,footprint);
    float cut=dim.y*(.42-.68*h*h);
    if(rand>.564)room=mix(room,float3(.448,.439,.404)*(.82+.088*slat*cos(q.y*142.)),smoothstep(cut,cut+.035,q.y));
    float slab=1.-smoothstep(.029,.115,abs(q.y+1.79));
    float2 deeper=q+slope*1.27;
    float stripe=1.-smoothstep(.021,.044,abs(fract(deeper.x/4.27)-.5));
    room*=.806+.346*rand-.16*stripe-.39*slab;
    room+=float3(.128,.113,.084)*smoothstep(.79,.84,h)*smoothstep(1.,1.38,deeper.y);
    gl+=.044*(rand-.5);
  }
  float3 coating=mix(tower?float3(.638,.839,.938):float3(.78,.896,.94),float3(.948,.973,.977),h*.6);
  float dust=mid*(.008*noise(st*float2(26.,1.4))+.013*smoothstep(.73,.95,noise(st*float2(8.2,.41))));
  float3 transmitted=room*float3(.975,1.002,1.019)*(.92+.08*access)+.007*l;
  if(school||dorm){
    float2 seam=min(fract(cell),1.-fract(cell));
    float contact=1.-smoothstep(.001,.045,min(seam.x,seam.y));
    transmitted*=1.-.19*contact;
    ref=ref*(.86+.14*access);
  }
  ref=min(ref,1.98);
  a=sqrt(mix(transmitted*transmitted,ref*ref*coating,gl))+dust*(.29+.71*l);
  a+=float3(1,.926,.77)*pow(saturate(dot(rd,sun)),830.)*(.315+1.19*l);
 }else if(k>=15&&k<=21){
  wrap=.775;
  float2 leafcoord=float2(p.x+.63*p.y,p.z-.87*p.y);
  float v=mix(.5,noise(leafcoord*9.),1.-smoothstep(.06,.21,footprint));
  if(k==15||k==17){
   float small=mix(.5,noise(leafcoord*24.),mid);
   float var=noise(leafcoord*.77);
   float gleam=pow(saturate(dot(reflect(dir,n),sun)),12.);
   a*=mix(float3(.804,.873,.823),float3(1.079,1.066,.956),var);
   a+=float3(.089,.121,.086)*gleam*l;
   a*=float3(.965,.976,.923)*(.802+.297*v+.147*small);
   a+=float3(.053,.046,.004)*smoothstep(.46,.81,small);
   float phase=noise(leafcoord*.279+1.75);
   float blade=dot(n,sun);
   float fleck=noise(leafcoord*float2(3.92,7.913)+.16*float2(sin(2.1*t),cos(2.8*t)));
   a*=.863+.212*phase+.082*fleck;
   a*=mix(float3(.89,.969,1.02),float3(1.14,1.056,.972),saturate(phase*.68+.34*fleck));
   float transmit=saturate(-blade)*smoothstep(.28,.92,dot(sun,dir));
   a+=float3(.126,.157,.018)*transmit*l;
   a+=float3(.063,.083,.052)*pow(saturate(dot(reflect(dir,n),sun)),39.)*l;
   wrap=.52;

  }
  a*=.891+.208*v+.048*saturate(p.y*.1);
  if(k==16||k==21){
   if(p.x< -21. && p.x> -231. && p.z>409. && p.z<440.)a=a*float3(1.,.953,.986)+float3(.014,.012,.036);
   else {a*=float3(1.028,.938,.965);a+=.028;}
   float transmitted=pow(saturate(dot(dir,sun)),3.)*(.28+.72*saturate(dot(-sun,n)));
   float scattered=.14+.076*noise(leafcoord*.866);
   l=mix(l,1.,(.31+.69*transmitted)*scattered);
   a+=float3(.134,.087,.051)*transmitted*l;
   a*=.92+.143*noise(leafcoord*14.3);
   a+=float3(.042,.047,.041)*l;
   wrap=.852;
  }
 }
 else if(k>=74){return float4(0.);}
 else if(k==72||k==73){
  int part=int(i.drop.y*.2);
  float u=i.drop.x,arc=i.drop.y-float(part)*5.;
  n=normalize(n);
  float facing=saturate(-dot(dir,n));
  float h=saturate(dot(normalize(sun-dir),n));
  float edge=pow(1.-facing,3.4);
  // Wet skin and soft skylight with a brighter meniscus at the water line.
  float3 filmDir=reflect(dir,n);
  float3 environment=min(float3(1.54),sky(filmDir,t,clouds))*smoothstep(-.15,.44,filmDir.y);
  float3 pigment=(k==72)?a*float3(.899,.878,.855):a*float3(.962,.958,.989);
  float3 lit=illum(pigment,n,max(l,.44),.135,access);
  lit*=.898+.1*saturate(n.y+.66);
  lit=mix(lit,environment,.049+.39*edge);
  float3 glint=float3(1.,.966,.86)*(.25*pow(h,62.)+.32*pow(h,214.));
  if(part<=1){
   float2 scale=float2((u-.249)/.0228,arc*3.81972);
   scale.y+=.075*sin(scale.x*.56)+.083*sin(scale.x*.173);
   scale.x-=.5*fmod(floor(scale.y+.5),2.);
   float grain=hash(floor(scale+.5));
   float2 local=fract(scale+.5)-.5;
   float rim=local.x+1.22*local.y*local.y;
   float pattern=smoothstep(.213,.272,u)*(1.-smoothstep(.716,.799,u));
   float line=exp(-155.*(rim-.395)*(rim-.395));
   float3 hn=normalize(n+float3((grain-.48)*.126+.117*local.x,.22*local.y,0));
   float micro=pow(saturate(dot(hn,normalize(sun-dir))),93.);
   float flash=pow(saturate(reflect(dir,hn).y),8.);
   float pearl=.17*exp(-31.*dot(local+float2(.19,.17),local+float2(.19,.17)));
   lit*=1.+pattern*(pearl-.183*line+.116*(grain-.65));
   lit+=pattern*float3(.93,.971,1.)*(.36*micro+.129*flash*grain+.061*line*grain);
   lit+=float3(.132,.166,.172)*edge+glint*.73;
   lit+=float3(.063,.081,.099)*pow(saturate(n.y),3.);
   float finShade=exp(-pow(abs((u-.276)*11.),2.)-pow(abs((arc-1.97)*3.),2.));
   lit*=1.-.16*finShade;
  }else if(part==2){
   float thin=.18+.15*(1.-facing);
   lit=mix(lit,float3(.459,.621,.604),thin)+.33*glint+.116*edge+.052*environment;
  }else if(part==3){
   lit+=glint+float3(.07,.10,.13)*pow(saturate(n.y),2.);
  }else{lit+=glint*.25;}
  float meniscus=1.-smoothstep(.238,.267,p.y);
  return float4(mix(lit,float3(.67,.89,.81),.45*meniscus),1.);
 }
 else if(k==71){wrap=.76;l=.85;a*=.91+.23*noise((p.xy+p.z)*707.);}
 else if(k>=40){
  wrap=.473;l=.68;
  if(c.lens.w==4.){
    n=normalize(n);
    float front=saturate(-dot(dir,n));float rim=pow(1.-front,3.);
    float2 st=i.drop;
    bool feather=st.x>=-.004;
    if(feather){
      float tip=smoothstep(.65,1.,st.x);
      float line=st.x-abs(st.y)*.173;
      float fineBarb=sin(line*343.+.49*sin(st.x*21.));
      float barb=noise(float2(line*136.,st.y*2.8));
      float shaft=1.-smoothstep(.011,.068,abs(st.y));
      a*=.893+.074*st.x+.043*barb+.032*fineBarb+.092*shaft;
      a+=float3(.064,.043,.017)*tip*rim;
    }
    float occ=.79+.21*smoothstep(-.058,.082,p.y-pose(paths,c.par.x,0).y);
    float3 diffuse=illum(a,n,.33+.55*l,.36,access);
    float3 cream=float3(1.,.941,.81);
    float sheen=pow(saturate(dot(normalize(sun-dir),n)),9.5);
    float3 shaded=diffuse*occ*.967+cream*(.046+.113*sheen)*rim*smoothstep(.42,.8,a.r);
    return float4(shaded,1.);
  }
  a*=.913;
 }

 else if(k==30){
  n=normalize(n);
  float2 q=i.drop;
  float rad=length(q);
  float vein=smoothstep(.13,.54,rad)*(.5+.5*cos(atan2(q.y,q.x+1.2)*39.+q.x*1.72));
  float tip=smoothstep(.34,.87,q.x);
  float base=1.-smoothstep(-1.,-.21,q.x);
  float thickness=.64+.36*abs(dot(n,sun));
  float back=saturate(dot(dir,sun));
  float side=pow(1.-saturate(-dot(n,dir)),2.44);
  a=mix(a,float3(.947,.356,.403),.546*base+.064*vein);
  a=mix(a,float3(.998,.931,.877),.259*tip);
  wrap=.958;
  l=.296+.704*l;
  a*=.936+.125*thickness;
  a+=float3(1.,.821,.594)*(.135*side+.134*tip+.042*vein)*back*l;
 }
 else if(k==33){
  float2 st=uv*51.;a*=.93+.129*noise(st*.07)+.17*(noise(st)-.5)+.115*(hash(st*2.)-.5);
  gloss=.125;
 }
 else if(k==34){a=float3(1.,.693,.227);gloss=.65;l=max(l,.68);}
 else{
  if(k==35){
   float2 q=float2(p.x+p.z*.683,p.y);
   a*=float3(.92,.962,.945)*(.874+.166*fbm(q*2.11)+.138*(noise(q*97.)-.5)*fine);
   a*=1.-.26*smoothstep(.88,.99,noise(q*float2(2.,15.)+.52*noise(q*2.89)));
   float2 rock=float2(p.x*.75-p.z*.66,p.y);
    float grain=fbm(rock*5.2+noise(rock*2.1)*1.65);
    float vein=abs(noise(rock*float2(1.7,1.13)+.32*grain)-.46);
    a*=.59+.71*grain+.20*(noise(rock*88.)-.5);
    a*=1.-.34*(1.-smoothstep(.002,.028,vein));
    a+=.16*smoothstep(.56,.77,grain);
    gloss=.054;
  }else if(k==36){
   float2 q=p.xz;float r=length(q);float angle=atan2(q.y,q.x);
   float2 cobble=float2(angle*round(max(.6,r)*50.0)*.159155,r*8.6);
   cobble.x+=.5*fmod(floor(cobble.y),2.);
   a*=.986+(.31*(hash(cobble)-.5)-.45*joints(cobble,.105))*mid;
   a*=.971+.072*noise(uv*.36);
  }else if(k==37){wrap=.46;a*=.83+.34*noise(p.xz*13.);}
  else if(k==7){
   float2 brick=uv*float2(3.9,12.8);brick.x+=floor(brick.y)*.5;
   float brickTone=hash(brick);
   float joint=joints(brick,.082)*mid;
   float ledge=smoothstep(.84,.991,fract(brick.y))-.6*(1.-smoothstep(.04,.18,fract(brick.y)));
   a*=float3(.946,.968,.99)*(.937+.117*noise(uv*.663)+.061*ledge*mid-.078*joint);
   float bloom=pow(noise(uv*float2(1.4,.5)),4.)*smoothstep(.45,.92,noise(uv*12.4));
   a=mix(a,float3(.67,.633,.582),.24*bloom);
   a*=mix(float3(.916,.875,.841),float3(1.053,1.091,1.112),brickTone);
   a=mix(a,float3(.546,.509,.449),joints(brick,.086)*mid*close*.61);
   a*=.936+.084*noise(uv*1.49);
  }else if(k==10||k==14){
   a*=.833+.224*noise(uv*float2(31,1.57))+.091*noise(uv*float2(63,5.4));gloss=.065;
  }else if(k==3){
   a*=.797+.22*fbm(uv*.46)+.087*noise(uv*3.2);a*=1.-.096*joints(uv/2.23,.029)*close;
  }else if(k==9 && abs(p.x-(p.x>0.?32.714:-39.448))<1.45 && abs(p.z-(p.x>0.?147.958:146.973))<1.45 && p.y>8.85 && p.y<9.36){
   float u=p.x+p.z;
   float runoff=noise(float2(u*81.,p.y*3.));
   a*=.85+.27*runoff+.1*(noise(float2(u,p.y)*137.)-.5);
   if(i.col.r<.16){a+=float3(.022,.029,.028)*runoff;gloss=.21;}
   else{a*=.94+.065*noise(float2(u*28.,p.y));gloss=.07;l=max(l,.42);wrap=.74;}
  }else if(k==9){gloss=.34;}
  else if(k==11){gloss=.15;a*=.937+.122*noise(uv*5.7);}
  else if(k==25){
   float2 a0=uv+noise(uv*2.5)*.03;
   float track=abs(uv.y-426.765+(uv.x+173.)*.035);
   float wheel=exp(-14.*pow(abs(track-1.82)-.748,2.));
   float aggregate=mid*(noise(a0*31.)-.5);
   float patch=noise(uv*.69)*.51+.49*noise(uv*.12);
   float crack=1.-smoothstep(.001,.021,abs(noise(a0*.941)+.06*noise(a0*21.)-.46));
   a*=.871+.208*patch+.094*aggregate+.117*fbm(uv*2.31)-.061*wheel;
   a*=1.-.29*crack*fine*smoothstep(.51,.8,patch);
   a*=1.-.17*smoothstep(3.02,3.51,track)*(track<3.7?1.:0.);
   gloss=.186;
  }
  else if(k==22){
   float grit=hash(uv*103.)-.5;
   a*=.957+.067*noise(uv*7.7)+.069*noise(uv*31.)+.185*grit*close;
   a*=1.-.08*smoothstep(.25,.7,noise(uv*1.7));
   gloss=.072;
  }
  else if(k==12){a=float3(1.,.972,.898);l=.743;wrap=.78;gloss=.28;}
  else{
   if(k==13 && abs(p.x-(p.x>0.?32.714:-39.448))<1.84 && abs(p.z-(p.x>0.?147.958:146.973))<1.84){
    float grit=hash(uv*220.)-.5;
    a*=.98+.283*grit*close+.095*(noise(uv*40.)-.5);
   }else if(k==24 && ((p.x< -248. && p.x> -434. && p.z>43. && p.z<143.)||(p.x< -117. && p.x> -225. && p.z>437. && p.z<457.))){
    a*=.975+.148*close*(hash(uv*121.)-.5)+.048*(noise(uv*5.)-.5);
   }else if(k==24||k==13){
    float2 block=uv/(k==24?float2(.68,1.04):float2(1.29,.79));
    a*=1.-close*(.237*mid*joints(block,.021)+.066*hash(block));
   }
   a*=.946+.071*noise(uv*float2(2.5,.94))+.044*noise(uv*float2(18.,2.2));
   a*=1.+.126*fine*close*(hash(uv*75.)-.5);
  }
  if(k!=12&&p.y>.39&&abs(n.y)<.6)a*=.82+.18*smoothstep(.27,2.06,p.y);
 }
 if((k==24||k==3||k==13)&&p.y<.71&&p.x< -104.&&p.x> -427.&&p.z>398.&&p.z<457.){
   float wear=.55*noise(p.xz*.46)+.28*noise(p.xz*1.26)+.17*noise(p.xz*8.1);
   a=mix(a,float3(.719,.616,.456),.139*wear*wear);
   a*=.961+.082*noise(p.xz*.197)+.082*(wear-.5);
   gloss=.09;
 }
 if(k==15||k==17||k==18||k==2){
   float deep=dot(a,float3(.32,.55,.13));
   a=mix(float3(deep),a,.71)*float3(.901,.912,.949);
   if(k==15||k==17)a*=.907+.214*saturate(n.y*.5+.5);
 }
 if(k!=6&&k!=4&&k!=31){
  a=illum(a,n,l,wrap,access);
  float spec=pow(saturate(dot(reflect(dir,n),sun)),k==9?120.:49.);
  a+=gloss*(spec*l+.18*pow(1.-saturate(-dot(dir,n)),4.));
 }
 if(k==15||k==17||k==16||k==21) {
   float back=pow(saturate(dot(dir,sun)),3.4);
   a+=l*float3(1.,.772,.469)*back*(.081+.179*saturate(dot(n,-sun)));
 }
 float halo=pow(saturate(dot(dir,sun)),4.3);
 float fog=1.-exp(-dist*((mix(.00078,.00031,smoothstep(50.,150.,c.eye.y)))+.00046*halo));
 float3 air=mix(float3(.851,.916,.963),float3(1.067,.982,.864),halo);
 a=mix(a,air,min(.997,fog+.59*smoothstep(850.,1850.,dist)));
 if(dist>1100.)a=mix(a,sky(dir,c.par.x,clouds),smoothstep(1100.,1680.,dist));
 a+=float3(1.,.74,.44)*.046*halo;
 return float4(a,1.);
}
float3 tone(float3 v){
 v=max(v,.0);
 // Compress luminance first to retain colour in the cream highlights of petals and stone.
 float peak=max(v.x,max(v.y,v.z));
 if(peak>.758){
   float k=(peak-.758)/.254;
   v*=(.758+.254*(1.-exp(-k)))/peak;
   v=mix(v,float3(1.),.878*smoothstep(1.38,3.90,peak));
 }
 return v;
}
kernel void finish(depth2d<float> detail [[texture(3)]],texture2d<float> clouds [[texture(2)]],texture2d<float,access::read> col [[texture(0)]],depth2d<float,access::read> z [[texture(1)]],device uchar4*out [[buffer(0)]],device half4*acc [[buffer(1)]],constant Camera&c [[buffer(2)]],uint2 id [[thread_position_in_grid]]){
 uint w=col.get_width(),h=col.get_height(),i=id.x+id.y*w;
 if(id.x>=w||id.y>=h)return;
 float2 uv=(float2(id)+.5)/float2(w,h)-.5;
 float2 pixel=uv-float2(.5,-.5)*c.jitter;
 float3 dir=normalize(c.f+(pixel.x*c.r-pixel.y*.5625*c.u)*2./c.par.y);
 float4 a=col.read(id);
 float z0=.11/max(1e-6,z.read(id));
 float3 heaven=sky(dir,c.par.x,clouds);
 a.rgb+=(1.-a.w)*heaven;
 float depth=c.lens.x;
 float coc=min(.0091,abs(1.-depth/z0)*c.lens.y)*w;
 if(coc>.65){
   float3 sum=a.rgb;float mass=1.;
   float rot=hash(float2(id))*.61;
   int taps=coc>6.?46:18;
   for(int j=0;j<taps;j++){
     float phase=j*2.399963+rot,rad=coc*sqrt((j+.5)/taps);
     int2 offset=int2(round(rad*float2(cos(phase),sin(phase))));
     uint2 q=uint2(clamp(int2(id)+offset,int2(0),int2(w-1,h-1)));
     float zz=z.read(q);
     float4 b=col.read(q);
     b.rgb+=(1.-b.a)*heaven;
     float lum=dot(b.rgb,float3(.28,.59,.13));
     float wt=(z0<depth||zz<.11/z0*1.5+.009/depth)?1.:.02;
     wt*=.78+.78*min(1.5,lum*lum);
     sum+=wt*b.rgb;mass+=wt;
   }
   a.rgb=mix(a.rgb,sum/mass,smoothstep(.65,1.7,coc));
 }
 if(z0<255.){
   float occ=0;
   for(int j=0;j<9;j++){
     float d=j*2.4;float radius=(2.+2.8*j)*min(1.,float(w)/2048.);
     int2 delta=int2(round(float2(cos(d),sin(d))*radius));
     float d1=z0-.11/max(1e-6,z.read(uint2(clamp(int2(id)+delta,int2(0),int2(w-1,h-1)))));
     float d2=z0-.11/max(1e-6,z.read(uint2(clamp(int2(id)-delta,int2(0),int2(w-1,h-1)))));
     float eps=z0*max(1.,radius)*.55/w;
     if(max(abs(d1),abs(d2))<3.8)occ+=saturate((d1+d2-.45*eps)/eps)*(1.-smoothstep(.65,3.8,max(d1,d2)));
   }
   a.rgb*=1.-occ*.052;
 }
 float3 glow=0.;
 for(int n=0;n<14;n++){
   float ang=float(n)*2.4, rad=(1.+n*2.4)*w/1920.;
   float2 q=float2(id)+rad*float2(cos(ang),sin(ang));
   float4 g=col.read(uint2(clamp(q,float2(0),float2(w-1,h-1))));
   g.rgb+=(1.-g.a)*heaven;
   glow+=min(float3(1.7),g.rgb)*smoothstep(.71,1.18,dot(g.rgb,float3(.32,.52,.16)));
 }
 a.rgb+=glow*float3(1.,.91,.814)*.00184;
 float facing=dot(sun,c.f);
 if(facing>.58){
   float2 light=.5*c.par.y*float2(dot(sun,c.r),-dot(sun,c.u)*1.77778)/facing;
   float2 delta=light-uv;
   float distanceToSun=length(delta*float2(1.,.5625));
   float halo=exp(-distanceToSun*3.8);
   if(c.lens.w>=14.&&c.lens.w<=16.){
     // Integrate light through the same canopy shadow map that lights the road.
     constexpr sampler cmp(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
     float reach=min(27.,z0/max(.5,dot(dir,c.f)));
     float fill=0.;
     float seed=hash(float2(id));
     for(int j=0;j<18;j++){
       float along=reach*(float(j)+seed)/18.;
       float3 pos=c.eye+dir*along;
       float3 shadow=lightUV(pos,c.area);
       float sunlight=detail.sample_compare(cmp,shadow.xy,shadow.z);
       fill+=sunlight*exp(-.046*along);
     }
     float3 sunPos=lightUV(c.eye+sun*.08,c.area);
     float clear=0.;
     for(int k=0;k<16;k++){
       float rad=sqrt((k+.5)/16.)*.112,ang=2.4*k;
       clear+=detail.sample_compare(cmp,sunPos.xy+rad*float2(sin(ang),cos(ang))/c.area.z,sunPos.z);
     }
     clear*=.0625;
     float scatter=fill*reach*.000236*pow(saturate(dot(dir,sun)),7.);
     float glare=.078*halo*clear+.127*exp(-distanceToSun*12.)*clear;
     a.rgb+=float3(1.,.812,.535)*(scatter+glare);
   }else a.rgb+=float3(1.,.77,.489)*halo*.064*smoothstep(.64,.96,facing);
 }
 float y=dot(a.rgb,float3(.243,.667,.09));
 a.rgb=mix(float3(y),a.rgb,.993);
 a.rgb*=c.lens.z*1.0614;
 // A small exposure compensation in the two shots below the tree canopy.
 if(c.lens.w==4.||c.lens.w==12.)a.rgb*=1.080;
 a.rgb=tone(a.rgb);
 a.rgb+=.029*sin((min(1.,y)-.477)*5.39);
 a.rgb+=float3(-.006,.002,.012)*(1.-smoothstep(.06,.53,y));
 a.rgb+=float3(.011,.003,-.008)*smoothstep(.31,.81,y);
 a.rgb*=1.-.205*dot(uv,uv);
 a.rgb=a.rgb*.998+float3(.012,.013,.014);
 // Lens response above diffuse white. Keep the RGB ratios through the shoulder.
 float peak=max(a.r,max(a.g,a.b));
 if(peak>.929)a.rgb*=(.929+.067*(1.-exp(-14.92537*(peak-.929))))/peak;
 if(c.par.z>0)a+=float4(acc[i]);
 if(c.par.z+1<c.par.w){acc[i]=half4(a);return;}
 float grain=(hash(float2(id)+floor(c.par.x*30.)*13.0)-.5)*.0065;
 out[i]=uchar4(uchar3(saturate(a.rgb/c.par.w+grain)*255.+.5),255);
}
