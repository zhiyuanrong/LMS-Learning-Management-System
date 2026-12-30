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
  uniform float u_phase;

  void main() {
    vec2 local = (v_uv - 0.5) * vec2(u_aspect, 1.0);
    float t = u_phase;
    // Two overlapping fields produce local eddies instead of moving the whole image.
    vec2 flow = vec2(
      sin(local.y * 10.0 + local.x * 3.0 + t),
      cos(local.x * 9.0 - local.y * 4.0 - t)
    );
    flow += 0.48 * vec2(
      sin(local.y * 19.0 - local.x * 8.0 - 2.0 * t),
      cos(local.x * 15.0 + local.y * 7.0 + 2.0 * t)
    );
    vec2 uv = 0.5 + (v_uv - 0.5 + 0.026 * flow /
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
      draw(value: number) {
        if (gl.isContextLost()) return false;
        gl.uniform1f(phase, value);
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
