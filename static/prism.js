// A sheet of white glass seen through an advected, dispersive film.
const prismSource = `#version 300 es
precision highp float;
in vec2 st;
out vec4 pixel;
uniform float phase;
uniform vec2 hover;
uniform float energy;
uniform vec4 wake; // drag, proximity, velocity
uniform vec3 pulse; // ripple origin and time since pointer down
float bell(float x){return exp(-x*x);}
vec2 curl(vec2 p,vec2 c,vec2 axes,float amount) {
    vec2 d=(p-c)/axes;
    float s=amount*exp(-dot(d,d));
    return c+axes*mat2(cos(s),sin(s),-sin(s),cos(s))*d;
}
// Reference colors in sRGB. Cream separates the cool and warm folds.
vec3 spectrum(float q){
    float h=4.*(1.-abs(2.*fract(q+.07)-1.));
    vec3 navy=vec3(0.,48.,73.)/255.;
    vec3 sky=vec3(102.,155.,188.)/255.;
    vec3 cream=vec3(253.,241.,213.)/255.;
    vec3 red=vec3(193.,17.,31.)/255.;
    vec3 oxblood=vec3(121.,0.,0.)/255.;
    vec3 c=mix(navy,sky,smoothstep(0.,1.,h));
    c=mix(c,cream,smoothstep(1.,2.,h));
    c=mix(c,red,smoothstep(2.,3.,h));
    return mix(c,oxblood,smoothstep(3.,4.,h));
}
vec3 film(float d,float h,float breadth,float light) {
    float t=d/breadth;
    vec3 body=spectrum(h+.10*t);
    vec3 glass=spectrum(h-.074+.105*t);
    float rim=bell((t-.12)*44.);
    float caustic=bell((t-.22)*8.);
    float core=bell((t-.46)*3.);
    float back=bell((t+.42)*3.1);
    float glint=bell((t-.04)*14.);
    float shade=bell((t+.17)*48.);
    vec3 density=(1.-body)*(.8*rim+.48*caustic+.19*core)
                +(1.-glass)*(.195*back+.3*shade+.043*bell(t));
    density*=1.-.99*glint;
    return min(vec3(1.),density*light);
}
vec3 layer(vec3 a, vec3 b){ float v=max(a.r,max(a.g,a.b))-max(b.r,max(b.g,b.b));return mix(b,a,smoothstep(-.14,.14,v)); }
void main() {
    float t=phase;
    vec2 p=vec2(st.x*3.75,1.-st.y);
    // Local lens, shear and delayed wake. Keep the type and data in screen space.
    vec2 delta=p-hover*vec2(3.75,1.);
    float d=length(delta);
    float lens=exp(-d*d*3.4)*wake.z;
    vec2 drag=wake.xy;
    float wakeDepth=exp(-dot(delta+drag,delta+drag)*5.)*wake.w;
    p+=lens*(delta*.53+vec2(delta.y,-delta.x)*.32-drag*.58);
    p+=wakeDepth*.048*vec2(sin(delta.y*7.+t),cos(9.*delta.x-t));
    vec2 click=p-pulse.xy*vec2(3.75,1.);
    float ripple=bell((length(click)-pulse.z*.78)*7.)*exp(-pulse.z*2.4);
    p+=click*.36*ripple;
    p.y+=.034*sin(4.*p.x+t)+.021*sin(7.*p.x+3.*p.y-t);
    p.x+=.032*sin(4.*p.y+2.*p.x+t);
    p=curl(p,vec2(3.42,.28),vec2(.56,.45),0.94+.18*cos(t));
    p=curl(p,vec2(2.35,.35),vec2(.62,.43),-0.42+.12*sin(t));
    p=curl(p,vec2(1.63,.65),vec2(.58,.39),0.4+.19*sin(t));
    p=curl(p,vec2(2.96,.68),vec2(.5,.34),-1.23+.15*cos(t));
    p=curl(p,vec2(3.21,.66),vec2(.28,.25),1.28+.21*sin(t));
    p=curl(p,vec2(.45,.45),vec2(.47,.41),-1.48+.15*cos(t));
    p=curl(p,vec2(.73,.74),vec2(.47,.29),.79-.16*sin(t));
    p=curl(p,vec2(.23,.78),vec2(.27,.26),1.24+.18*cos(t));
    p=curl(p,vec2(1.23,.22),vec2(.69,.33),.51+.1*cos(t));
    p=curl(p,vec2(.38,.4),vec2(.58,.54),.29-.18*sin(t));
    float x=p.x,y=p.y;
    float u=x+.068*sin(5.*y+2.*x)+.023*sin(7.*x+5.*y+.6*cos(t));
    float v=y-.53-.255*sin(4.0*u+3.5)-.078*cos(6.*x-2.*y+.4*sin(t))+.017*sin(10.*u+4.*y+.25*sin(t));
    float hue=.59*u-.33+.135*sin(5.*x+4.*y)+.036*sin(t)-.27*bell((u-.72)*2.15)+.088*lens;
    float w=.32+.15*sin(3.35*x+2.*y);
    float intensity=1.16+.38*sin(7.4*x-3.*y);
    vec3 col=film(v,hue,w,intensity);
    col=layer(col,film(-v+.27+.175*sin(5.*u-2.*y),hue-.248,.42,.93));
    col=layer(col,film(v+.39+.153*sin(4.*x+4.*y),hue-.15,.35,.72));
    col=layer(col,film(-v+.64+.09*sin(x*7.),hue-.13,.25,.5));
    col=layer(col,film(v+.16+.13*sin(4.6*x+2.*y+.2*cos(t)),hue+.32,.156,.74));
    // Clear space to the left. Raise dispersion locally while the film is touched.
    float weight=.085+.87*smoothstep(.22,.56,st.x);
    weight+=lens*(1.-weight)*.46;
    col=1.-col*weight*(.80+.20*sin(st.x*4.+.2))*(1.+energy*.24+lens*.23);
    pixel=vec4(col,1.);
}`;
function prismRenderer(canvas) {
  const gl = canvas.getContext("webgl2", {
    alpha: false,
    antialias: false,
    depth: false,
    stencil: false,
    powerPreference: "low-power",
  });
  if (!gl) return null;
  const prog = gl.createProgram();
  function attach(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS))
      throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(prog, s);
    gl.deleteShader(s);
  }
  attach(
    gl.VERTEX_SHADER,
    `#version 300 es
 out vec2 st;
 void main(){st=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(st*2.-1.,0.,1.);}`,
  );
  attach(gl.FRAGMENT_SHADER, prismSource);
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS))
    throw Error(gl.getProgramInfoLog(prog));
  gl.useProgram(prog);
  const [time, pointer, light, flow, click] = [
    "phase",
    "hover",
    "energy",
    "wake",
    "pulse",
  ].map((k) => gl.getUniformLocation(prog, k));
  return (
    t = 0,
    x = -1,
    y = -1,
    e = 0,
    dx = 0,
    dy = 0,
    hover = 0,
    motion = 0,
    px = -1,
    py = -1,
    age = 10,
  ) => {
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.uniform1f(time, t);
    gl.uniform2f(pointer, x, y);
    gl.uniform1f(light, e);
    gl.uniform4f(flow, dx, dy, hover, motion);
    gl.uniform3f(click, px, py, age);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
}

// The static fallback is a high resolution still from this same program.
function animateFilm(canvas) {
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const weak =
    navigator.hardwareConcurrency <= 4 ||
    navigator.deviceMemory <= 4 ||
    navigator.connection?.saveData;
  const surface = canvas.parentElement;
  let cap = weak ? 255000 : 935000;
  let draw,
    failed = false,
    visible = false,
    frame,
    timer,
    last = 0,
    seconds = 0,
    slow = 0;
  let x = 0.5,
    y = 0.5,
    tx = 0.5,
    ty = 0.5,
    dragX = 0,
    dragY = 0,
    speed = 0,
    inside = false,
    pressure = 0,
    energy = 0;
  let px = -1,
    py = -1,
    age = 10;
  function fit() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    const scale = Math.min(devicePixelRatio, 1.8, Math.sqrt(cap / (w * h)));
    const width = Math.round(w * scale),
      height = Math.round(h * scale);
    if (canvas.width !== width || canvas.height !== height) {
      canvas.style.visibility = "hidden";
      canvas.width = width;
      canvas.height = height;
    }
  }
  function tick(now) {
    const dt = last ? Math.min(200, now - last) : 16;
    seconds += dt / 1000;
    last = now;
    age += dt / 1000;
    slow = dt > 135 ? slow + 1 : 0;
    if (slow >= 5) {
      if (cap <= 195000) {
        failed = true;
        sync();
        return;
      }
      cap = Math.floor(cap * 0.58);
      fit();
      slow = 0;
    }
    const ease = 1 - Math.exp(-dt / 72);
    const spring = 1 - Math.exp(-dt / 166);
    const dx = (tx - x) * 3.75,
      dy = ty - y;
    const velocity = Math.min(1, Math.hypot(dx, dy) * 4);
    x += (tx - x) * ease;
    y += (ty - y) * ease;
    dragX += (0.32 * Math.tanh(3 * dx) - dragX) * spring;
    dragY += (0.32 * Math.tanh(3 * dy) - dragY) * spring;
    speed += (velocity - speed) * spring;
    pressure += (Number(inside) - pressure) * (inside ? ease : spring);
    energy +=
      (Number(document.body.classList.contains("solving")) - energy) * spring;
    draw(
      (seconds * Math.PI) / 27,
      x,
      y,
      energy,
      dragX,
      dragY,
      pressure,
      speed,
      px,
      py,
      age,
    );
    canvas.style.visibility = "visible";
    const active =
      speed > 0.025 || age < 1.5 || Math.abs(pressure - Number(inside)) > 0.025;
    const fps = weak || cap < 350000 ? (active ? 22 : 12) : active ? 40 : 20;
    timer = setTimeout(
      () => {
        frame = requestAnimationFrame(tick);
      },
      Math.max(0, 1000 / fps - 7),
    );
  }
  function sync() {
    cancelAnimationFrame(frame);
    clearTimeout(timer);
    last = 0;
    if (failed || still.matches) canvas.style.visibility = "hidden";
    if (!visible || document.hidden || failed || still.matches) return;
    if (!draw) {
      try {
        draw = prismRenderer(canvas);
      } catch {
        draw = null;
      }
      if (!draw) {
        failed = true;
        return;
      }
    }
    fit();
    frame = requestAnimationFrame(tick);
  }
  function pointer(event) {
    if (!visible || !draw || failed || still.matches) return;
    const r = canvas.getBoundingClientRect();
    const u = (event.clientX - r.left) / r.width,
      v = (event.clientY - r.top) / r.height;
    inside = u >= 0 && u <= 1 && v >= 0 && v <= 1;
    if (!inside) return;
    if (pressure < 0.025) {
      x = u;
      y = v;
    }
    tx = u;
    ty = v;
    if (event.type === "pointerdown") {
      px = u;
      py = v;
      age = 0;
    }
  }
  canvas.addEventListener("webglcontextlost", (e) => {
    e.preventDefault();
    failed = true;
    sync();
  });
  canvas.addEventListener("webglcontextrestored", () => {
    failed = false;
    draw = null;
    sync();
  });
  new ResizeObserver(() => {
    if (draw && visible && !failed && !still.matches) fit();
  }).observe(surface);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    sync();
  }).observe(surface);
  for (const name of ["pointermove", "pointerdown"])
    window.addEventListener(name, pointer, { passive: true });
  for (const name of ["blur", "scroll", "pointercancel"])
    window.addEventListener(name, () => (inside = false), { passive: true });
  window.addEventListener("pointerup", (e) => {
    if (e.pointerType !== "mouse") inside = false;
  });
  document.addEventListener("pointerleave", () => (inside = false));
  still.addEventListener("change", sync);
  document.addEventListener("visibilitychange", () => {
    document.body.classList.toggle("inactive", document.hidden);
    sync();
  });
}
if (document.getElementById("prism"))
  animateFilm(document.getElementById("prism"));
