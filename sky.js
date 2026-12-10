// The skies on the homepage. The top of the page is a slow flight over clouds
// and city lights at night, and the bottom is the same flight at daybreak. A
// fragment shader draws each. Browsers without WebGL see the plain gradients in
// index.html instead.
{
  // What both skies are made of.
  const noise = `precision highp float;uniform vec2 R;uniform float T,P;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float no(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
// noise whose detail fades out before it gets smaller than a pixel
float fbm(vec2 p,float fp){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*mix(.5,no(p),1.-smoothstep(.2,.9,fp));p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;fp*=2.;a*=.5;}return s;}
`;

  // Over the city lights.
  const night = `// where the towns are, with ragged edges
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

  // Above the clouds. M runs from 0, night, through dawn to 1, full daylight.
  const day = `uniform float M;uniform sampler2D N;
// noise in three dimensions, read from a picture of it
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 vec2 uv=mod(i.xy+vec2(37.,239.)*mod(i.z,256.),256.)+f.xy;
 vec2 g=texture2D(N,(uv+.5)/256.).yx;return mix(g.x,g.y,f.z);}
// how far a point is below the cloud tops, which are heaped and rounded
float cloud(vec3 q,float fine){
 vec3 w=q*1.2;float f=.62*n3(w)+.55*n3(w*.31+40.)-.13;
 w=w*2.03+3.1;f+=.34*abs(2.*n3(w)-1.);
 w=w*2.11+5.7;f+=.19*abs(2.*n3(w)-1.);
 if(fine>0.){w=w*2.07+1.3;f+=.10*abs(2.*n3(w)-1.);w=w*2.13+8.2;f+=fine*.055*abs(2.*n3(w)-1.);}
 return f*2.3-2.95-q.y;}
float thick(vec3 q,float deep){return clamp(deep*2.6,0.,1.)*smoothstep(-2.6,-2.3,q.y);}
void main(){
 vec2 p=(2.*gl_FragCoord.xy-R)/R.y;float F=.62,as=R.x/R.y;
 vec2 r=vec2(p.x,p.y+.34)*F;float y=r.y,dawn=4.*M*(1.-M);
 vec3 high=mix(vec3(.020,.012,.075),vec3(.10,.30,.64),M)+dawn*vec3(.06,-.01,.04);
 vec3 low=mix(vec3(.30,.11,.48),vec3(.74,.85,.94),M)+dawn*vec3(.46,.10,-.16);
 vec2 at=vec2(min(as*.30,.42),.06+.13*M);float l=length(r-at);
 vec3 sun=mix(vec3(1.,.45,.30),vec3(1.,.91,.74),M)*smoothstep(.05,.5,M);
 vec3 glare=sun*(.34*exp(-l*3.)+.34*exp(-l*10.));
 vec3 c=mix(low,high,1.-exp(-max(y,0.)*3.4));
 if(y>0.){
  vec2 u=gl_FragCoord.xy/(26.*P),i=floor(u);vec2 o=(fract(u)-.2-.6*vec2(h1(i+9.),h1(i+31.)))*26.;
  c+=step(.7,h1(i))*pow(h1(i+53.),3.)*exp(-dot(o,o))*pow(1.-M,3.)*smoothstep(.03,.3,y);
  // ice cloud far overhead, combed into streaks by the wind
  float d=1./(y+.10);vec2 v=mat2(.91,.42,-.42,.91)*vec2(r.x*d+T*.006,d);
  v+=.5*vec2(n3(vec3(v*.8,2.)),n3(vec3(v*.8,9.)));
  float f=0.,k=.5;vec2 s=v*vec2(.7,2.6);
  for(int i=0;i<5;i++){f+=k*n3(vec3(s,4.));s=mat2(1.7,.5,-.5,1.9)*s+3.;k*=.5;}
  float ice=smoothstep(.44,.80,f)*smoothstep(.3,.7,n3(vec3(v*.45,30.)));
  c=mix(c,mix(low,vec3(1.,.98,.95),.7*M),ice*.75*smoothstep(0.,.12,y));
  c=1.-(1.-c)*(1.-glare);c+=sun*(.14*exp(-l*l*200.)+smoothstep(.036,.024,l))*M;
 }else{
  vec3 ray=normalize(vec3(r,1.)),eye=vec3(0.,0.,T*.22),to=normalize(vec3(at.x*.9,.42,.75));
  vec3 lit=mix(vec3(.36,.22,.66),vec3(1.,.965,.90),M)+dawn*vec3(.24,.06,-.14);
  vec3 dim=mix(vec3(.030,.016,.095),vec3(.27,.37,.55),M)+dawn*vec3(.10,-.07,-.06);
  vec3 sea=mix(vec3(.010,.006,.035),vec3(.12,.22,.38),M);
  // Walk along the ray from the cloud tops down, slower close to a cloud.
  float down=-ray.y,t=.25/down,end=min(2.6/down,60.),a=0.,j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));vec3 cl=vec3(0.);
  for(int k=0;k<120;k++){if(a>.98||t>end)break;
   vec3 q=eye+ray*t;float deep=cloud(q,1.-smoothstep(5.,14.,t)),m=thick(q,deep),stride=max(t*.009,deep>0.?.03:-deep*.35);
   if(m>.01){
    vec3 s=q+to*.16,s2=q+to*.45;float shade=thick(s,cloud(s,0.))+thick(s2,cloud(s2,0.));
    float b=exp(-1.9*shade)*(.25+.75*smoothstep(-2.2,-1.2,q.y));
    vec3 e=mix(dim,lit*mix(vec3(1.),vec3(1.05,.90,.68),exp(-l*2.6)*(.3+.7*M)),b);
    e=mix(low,e,exp(-t*.06));
    float w=(1.-exp(-m*stride*13.))*(1.-a);
    cl+=e*w;a+=w;}
   t+=stride*(k==0?.4+j*.6:1.);}
  c=mix(low,sea,exp(-.10/down))*(1.-a)+cl;
  c=mix(low,c,smoothstep(0.,.035,-y));
  c=1.-(1.-c)*(1.-glare*(.35+.65*exp(y*5.)));
 }
 c+=(h1(gl_FragCoord.xy+fract(T)*61.)-.5)/170.;
 gl_FragColor=vec4(c,1.);}`;

  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  fly('night', night);
  fly('day', day);

  function fly(id, sky) {
    const canvas = document.getElementById(id);
    const gl = canvas.getContext('webgl', { antialias: false, powerPreference: 'low-power' });
    if (!gl) return;
    const program = gl.createProgram();
    const add = (type, source) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, source);
      gl.compileShader(s);
      gl.attachShader(program, s);
    };
    add(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}');
    add(gl.FRAGMENT_SHADER, noise + sky);
    gl.linkProgram(program);
    if (gl.getProgramParameter(program, gl.LINK_STATUS)) start(canvas, gl, program);
  }

  function start(canvas, gl, program) {
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(program, 'a');
    gl.enableVertexAttribArray(a);
    gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    // The picture of noise. Red is green moved along, so that one look at it
    // gives two slices of the third dimension.
    const cell = (x, y) => (Math.imul((y & 255) * 256 + (x & 255) + 1, 2654435761) ^ Math.imul((y & 255) * 7919 + (x & 255) * 104729 + 13, 1597334677)) >>> 9 & 255;
    const pixels = new Uint8Array(256 * 256 * 4);
    for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) pixels.set([cell(x + 37, y + 239), cell(x, y)], (y * 256 + x) * 4);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 256, 0, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);

    const [R, T, P, M] = ['R', 'T', 'P', 'M'].map(n => gl.getUniformLocation(program, n));

    const begun = performance.now();
    let scale = Math.min(devicePixelRatio || 1, 1.5), last = 0, slow = 0, running = false;

    // Morning comes as the sky is scrolled into view.
    const morning = () => {
      const seen = (innerHeight - canvas.getBoundingClientRect().top) / canvas.clientHeight;
      const x = still ? 1 : Math.min(1, Math.max(0, (seen - .2) / .75));
      return x * x * (3 - 2 * x);
    };

    const draw = seconds => {
      const w = Math.max(1, canvas.clientWidth * scale | 0), h = Math.max(1, canvas.clientHeight * scale | 0);
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w;
        canvas.height = h;
        gl.viewport(0, 0, w, h);
      }
      gl.uniform2f(R, w, h);
      gl.uniform1f(T, seconds);
      gl.uniform1f(M, morning());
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
