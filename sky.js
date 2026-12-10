// The sky behind the homepage headline, a slow flight over clouds and city
// lights at night. One fragment shader draws all of it. Browsers without
// WebGL see the plain gradient in index.html instead.
{
  const shader = `precision highp float;uniform vec2 R;uniform float T,P;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float no(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
// noise whose detail fades out before it gets smaller than a pixel
float fbm(vec2 p,float fp){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*mix(.5,no(p),1.-smoothstep(.2,.9,fp));p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;fp*=2.;a*=.5;}return s;}
// where the towns are, with ragged edges
float built(vec2 g){return no(g*.55+3.)*.52+no(g*1.7+9.)*.28+no(g*5.3)*.20;}
float town(vec2 g){return smoothstep(.56,.76,built(g));}
// winding roads, a pixel or so wide however far away they are
float bend(vec2 q){return no(q+.7*no(q*1.6+5.))+.07*no(q*5.7)-.035;}
float road(vec2 g,float X,float many,float d,float px,float w){
 vec2 q=mat2(.83,.56,-.56,.83)*g*many;float f=bend(q);
 vec2 s=vec2(bend(q+vec2(.02,0.)),bend(q+vec2(0.,.02)))-f;s=mat2(.83,-.56,.56,.83)*s*50.*many;
 vec2 k=vec2(s.x*d,(s.x*X+s.y)*d*d)*px;float l=length(k);
 float o=abs(f-.5)/max(l,1e-4);return exp(-o*o/(w*w))*(1.-smoothstep(.08,.35,l));}
void main(){
 vec2 p=(2.*gl_FragCoord.xy-R)/R.y;float F=.62,px=2.*F/R.y;
 vec2 r=vec2(p.x,p.y+.34)*F;float y=r.y;
 float as=R.x/R.y;
 // three radial glows, violet behind the horizon, indigo to the left and magenta to the right
 vec2 a1=(p-vec2(0.,-.36))/vec2(as*.62,.78),a2=(p-vec2(-as*.85,.15))/vec2(as*.7,1.1),a3=(p-vec2(as*.8,-.30))/vec2(as*.5,.62);
 float g1=exp(-dot(a1,a1)),g2=exp(-dot(a2,a2)),g3=exp(-dot(a3,a3));
 vec3 hue=vec3(.42,.34,1.10)+g1*vec3(.36,.02,.18)+g2*vec3(-.10,.02,.12)+g3*vec3(.62,-.04,-.02);
 vec3 glow=g1*vec3(.105,.022,.215)+g2*vec3(.020,.012,.100)+g3*vec3(.120,.012,.095);
 vec3 air=hue,lamp=vec3(1.,.74,.46);
 float up=max(y,0.),haze=.15+.12*exp(-r.x*r.x*3.);
 float sky=.010+.07*exp(-up*3.2)+haze*exp(-up*13.);
 vec3 c=air*sky+glow;
 if(y>0.){
  // stars, in two sizes
  for(int k=0;k<2;k++){float s=(k==0?15.:58.)*P;vec2 u=gl_FragCoord.xy/s,i=floor(u);float n=h1(i+float(k)*71.);if(n>.72){vec2 o=.2+.6*vec2(h1(i+9.),h1(i+31.));float b=pow(h1(i+53.),k==0?3.5:2.),w=(k==0?.62:.95)*P;vec2 e=(fract(u)-o)*s;float tw=.82+.18*sin(T*1.6+n*90.);c+=b*tw*(k==0?.75:1.)*exp(-dot(e,e)/(w*w))*smoothstep(.03,.3,y);}}
 }else{
  float d=1./max(-y,.004),fly=T*.11;vec2 g=vec2(r.x*d,d+fly);
  float fog=1.-exp(-d*.075);vec3 far=air*(.08+haze)+glow;
  // Lights on the ground. Roads join the towns, streets and bright spots
  // fill them, and villages are small odd shapes scattered about.
  float raw=built(g),tw=smoothstep(.56,.76,raw),near=smoothstep(.43,.66,raw),deep=d*d*px;
  vec3 amber=vec3(1.,.52,.20),pale=vec3(1.,.86,.66);
  float fine=1.-smoothstep(.25,.9,deep*30.),hot=no(g*2.6+20.),lamps=.35+.65*no(g*34.);
  vec2 gr=mat2(.8,.6,-.6,.8)*g+.06*vec2(no(g*9.),no(g*9.+30.));
  float spot=mix(.10,smoothstep(.56,.92,no(gr*31.+40.)*.6+no(gr*70.)*.4),fine);
  float main_=road(g,r.x,.8,d,px,P*.95),side=road(g+7.,r.x,2.3,d,px,P*.7),lane=tw>0.||near>.3?road(g+3.,r.x,6.5,d,px,P*.65):0.;
  vec3 land=air*.004;
  land+=amber*main_*lamps*(.03+.35*smoothstep(.36,.56,raw)+1.1*near)+amber*side*lamps*near*(.35+.6*tw)+mix(amber,pale,.25)*lane*lamps*tw*1.1;
  land+=mix(amber,pale,smoothstep(.35,.75,hot))*spot*(near*.35+tw*(.8+2.2*hot*hot));
  land+=amber*tw*tw*.10+pale*tw*smoothstep(.6,.85,hot)*.12;
  land*=exp(-d*.045);
  for(int k=0;k<2;k++){float s=k==0?.21:.085,row=s/deep,vis=smoothstep(.6,2.5,row);if(vis>0.){vec2 b=floor(g/s);
   for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 id=b+vec2(i,j);float n=h1(id+float(k)*37.);vec2 q=(id+.15+.7*vec2(h1(id+5.),h1(id+17.)))*s;float t=town(q);
    if(n<(k==0?.085+.25*t:.022+.16*t)){float z=q.y-fly;if(z>.2){vec2 e=(r-vec2(q.x,-1.)/z)/px;
     float size=.004+.030*pow(h1(id+3.),3.),turn=(h1(id+61.)-.5)*1.2;
     vec2 half_=max(vec2(size/z,size*1.6/(z*z))/px,vec2(.75,.55)*P);
     vec2 o=vec2(e.x+e.y*turn,e.y)/half_;
     float edge=dot(o,o)*(.45+1.3*no(o*1.7+id*7.3));
     float l=.25+1.7*pow(h1(id+23.),3.);vec3 tint=mix(amber,pale,pow(h1(id+29.),1.5));
     land+=tint*l*vis*(exp(-edge*1.3)+.07*exp(-dot(o,o)*.10))*exp(-d*.035);}}}}}
  // cloud, as thin slices from its top to its base
  float a=0.;vec3 cl=vec3(0.);
  for(int k=0;k<14;k++){float q=float(k)/13.,hh=mix(.385,.45,q),e=hh*d;vec2 v=vec2(r.x*e,e+fly);float fp=e*e/hh*px;
   float cover=no(v*.62+vec2(4.,11.));vec2 w2=vec2(no(v*1.7+2.),no(v*1.7+40.));
   float f=fbm(v*vec2(2.3,2.7)+1.1*w2,fp*1.3);
   float lo=.505-.42*(cover-.5)+.17*(1.-q)*(1.-q);
   float m=smoothstep(lo,lo+.17,f);
   float w=m*(.13+.10*q)*(1.-a);
   float lit=mix(.60,.07,pow(q,.75));
   cl+=w*(air*lit+lamp*tw*.22*q);a+=w;}
  c=land*(1.-a)*(1.-a*.5)+cl;
  c=mix(c,far,fog)+glow*.22*(1.-fog);
  }
 c*=1.-.16*dot(p*.6,p*.6);
 c=pow(max(c,0.),vec3(.86));
 c+=(h1(gl_FragCoord.xy+fract(T)*61.)-.5)/170.;
 gl_FragColor=vec4(c,1.);}`;

  const canvas = document.getElementById('sky');
  const gl = canvas.getContext('webgl', { antialias: false, powerPreference: 'low-power' });
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (gl) {
    const program = gl.createProgram();
    const add = (type, source) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, source);
      gl.compileShader(s);
      gl.attachShader(program, s);
    };
    add(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}');
    add(gl.FRAGMENT_SHADER, shader);
    gl.linkProgram(program);
    if (gl.getProgramParameter(program, gl.LINK_STATUS)) start(program);
  }

  function start(program) {
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(program, 'a');
    gl.enableVertexAttribArray(a);
    gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    const [R, T, P] = ['R', 'T', 'P'].map(n => gl.getUniformLocation(program, n));

    const begun = performance.now();
    let scale = Math.min(devicePixelRatio || 1, 1.5), last = 0, slow = 0, running = false;

    const draw = seconds => {
      const w = Math.max(1, canvas.clientWidth * scale | 0), h = Math.max(1, canvas.clientHeight * scale | 0);
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w;
        canvas.height = h;
        gl.viewport(0, 0, w, h);
      }
      gl.uniform2f(R, w, h);
      gl.uniform1f(T, seconds);
      gl.uniform1f(P, Math.max(scale, .8));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };

    // Draw at most thirty times a second, and at fewer pixels on a device
    // that cannot keep up.
    const frame = now => {
      if (!running) return;
      requestAnimationFrame(frame);
      const passed = now - last;
      if (passed < 30) return;
      last = now;
      if (passed < 500) slow = Math.max(0, slow + (passed > 48 ? 1 : -.25));
      if (slow > 12 && scale > .5) { scale *= .75; slow = 0; }
      draw((now - begun) / 1000 + 30);
    };

    if (still) {
      draw(30);
      addEventListener('resize', () => draw(30));
    } else {
      // Rest while the sky is scrolled out of sight.
      new IntersectionObserver(([e]) => {
        const was = running;
        running = e.isIntersecting;
        if (running && !was) requestAnimationFrame(frame);
      }).observe(canvas);
    }
  }
}
