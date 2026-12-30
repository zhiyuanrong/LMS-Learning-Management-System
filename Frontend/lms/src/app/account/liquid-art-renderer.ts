// Distort the existing artwork with a small, continuously changing displacement
// field. No new artwork, video, external library, or server work is needed.
const vertex = `
  attribute vec2 a_position;
  varying mediump vec2 v_uv;
  void main() {
    v_uv = a_position * 0.5 + 0.5;
    gl_Position = vec4(a_position, 0.0, 1.0);
  }
`;

const fragment = `
  precision mediump float;
  varying mediump vec2 v_uv;
  uniform sampler2D u_image;
  uniform vec2 u_fit;
  uniform float u_aspect;
  uniform vec3 u_phase;

  void main() {
    vec2 local = (v_uv - 0.5) * vec2(u_aspect, 1.0);
    // Traveling waves, rather than a global oscillation. Each wave pushes
    // perpendicular to its direction of travel, like a small current.
    // The slower currents bend the faster ones to form organic eddies.
    float bend = sin(dot(local, vec2(5.1, -4.6)) + u_phase.z);
    vec2 p = local + 0.075 * vec2(bend, cos(dot(local, vec2(3.4, 6.2)) - u_phase.y));

    vec2 flow = 0.010 * vec2(0.91, -0.42) *
      sin(dot(p, vec2(5.1, 11.0)) - u_phase.x);
    flow += 0.018 * vec2(-0.53, 0.85) *
      sin(dot(p, vec2(10.0, 6.2)) + u_phase.y);
    flow += 0.014 * vec2(0.65, 0.76) *
      sin(dot(p, vec2(6.6, -5.6)) - u_phase.z);
    flow += 0.006 * vec2(-0.79, -0.61) *
      cos(dot(p, vec2(13.8, -17.9)) + u_phase.x + u_phase.y);

    // Reserve a small sampling margin so the original image never exposes
    // blank edges when the currents pull in different directions.
    vec2 uv = 0.5 + (v_uv - 0.5 + flow /
      vec2(clamp(u_aspect, 0.7, 1.6), 1.0)) * u_fit * 0.88;
    gl_FragColor = texture2D(u_image, uv);
  }
`;

function compile(gl: WebGLRenderingContext, type: number, source: string) {
  const shader = gl.createShader(type);
  if (!shader) return null;
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    gl.deleteShader(shader);
    return null;
  }
  return shader;
}

export function createLiquidRenderer(canvas: HTMLCanvasElement, image: HTMLImageElement) {
  const gl = canvas.getContext("webgl", {
    alpha: false, antialias: false, depth: false, stencil: false,
    powerPreference: "low-power", preserveDrawingBuffer: false,
  });
  if (!gl) return null;

  const vs = compile(gl, gl.VERTEX_SHADER, vertex);
  const fs = compile(gl, gl.FRAGMENT_SHADER, fragment);
  const program = gl.createProgram();
  const buffer = gl.createBuffer();
  const texture = gl.createTexture();

  function dispose() {
    gl?.useProgram(null);
    gl?.bindBuffer(gl.ARRAY_BUFFER, null);
    gl?.bindTexture(gl.TEXTURE_2D, null);
    if (vs) gl?.deleteShader(vs);
    if (fs) gl?.deleteShader(fs);
    if (program) gl?.deleteProgram(program);
    if (buffer) gl?.deleteBuffer(buffer);
    if (texture) gl?.deleteTexture(texture);
  }

  if (!vs || !fs || !program || !buffer || !texture) {
    dispose();
    return null;
  }

  try {
    gl.attachShader(program, vs);
    gl.attachShader(program, fs);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      dispose();
      return null;
    }

    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const position = gl.getAttribLocation(program, "a_position");
    const fit = gl.getUniformLocation(program, "u_fit");
    const aspect = gl.getUniformLocation(program, "u_aspect");
    const phase = gl.getUniformLocation(program, "u_phase");
    const sampler = gl.getUniformLocation(program, "u_image");

    if (position < 0 || !fit || !aspect || !phase || !sampler) {
      dispose();
      return null;
    }

    gl.enableVertexAttribArray(position);
    gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.uniform1i(sampler, 0);
    if (gl.getError() !== gl.NO_ERROR) {
      dispose();
      return null;
    }

    return {
      resize(width: number, height: number) {
        if (width <= 0 || height <= 0) return false;
        // Bound render resolution to about one megapixel, regardless of retina DPI.
        const scale = Math.min(window.devicePixelRatio || 1, 1.25, Math.sqrt(1_000_000 / (width * height)),
          2048 / Math.max(width, height));
        canvas.width = Math.max(1, Math.floor(width * scale));
        canvas.height = Math.max(1, Math.floor(height * scale));
        gl.viewport(0, 0, canvas.width, canvas.height);
        const panelRatio = width / height;
        const imageRatio = image.naturalWidth / image.naturalHeight;
        gl.uniform1f(aspect, panelRatio);
        gl.uniform2f(fit, Math.min(1, panelRatio / imageRatio), Math.min(1, imageRatio / panelRatio));
        return true;
      },
      draw(elapsedMs: number) {
        if (gl.isContextLost()) return false;
        // Wrap each independent clock at its own period. Sine/cosine and
        // their velocities match exactly on either side of the wrap.
        // The fastest current cycles in about one second; the other
        // two prevent the whole picture from visibly repeating.
        const angle = (period: number) => (elapsedMs % period) / period * 2 * Math.PI;
        gl.uniform3f(phase, angle(1100), angle(1733), angle(2617));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        return true;
      },
      dispose,
    };
  } catch {
    dispose();
    return null;
  }
}
