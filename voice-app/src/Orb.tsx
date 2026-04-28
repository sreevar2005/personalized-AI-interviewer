import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

export type OrbState = "idle" | "speaking" | "listening";

// Per-state targets for the orb uniforms. useFrame lerps current → target.
const STATE_PARAMS: Record<
  OrbState,
  { noiseAmp: number; noiseFreq: number; glow: number; speed: number }
> = {
  idle:      { noiseAmp: 0.14, noiseFreq: 1.4, glow: 0.35, speed: 0.45 },
  speaking:  { noiseAmp: 0.38, noiseFreq: 2.4, glow: 0.80, speed: 1.60 },
  listening: { noiseAmp: 0.22, noiseFreq: 1.9, glow: 0.55, speed: 1.00 },
};

const vertexShader = /* glsl */ `
  uniform float uTime;
  uniform float uNoiseAmp;
  uniform float uNoiseFreq;

  varying vec3 vNormal;
  varying vec3 vPosition;
  varying float vDisplacement;

  // --- 3D simplex noise (Ashima Arts / Stefan Gustavson) ---
  vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
  vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
  vec4 permute(vec4 x) { return mod289(((x * 34.0) + 1.0) * x); }
  vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }

  float snoise(vec3 v) {
    const vec2 C = vec2(1.0 / 6.0, 1.0 / 3.0);
    const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
    vec3 i  = floor(v + dot(v, C.yyy));
    vec3 x0 = v - i + dot(i, C.xxx);
    vec3 g = step(x0.yzx, x0.xyz);
    vec3 l = 1.0 - g;
    vec3 i1 = min(g.xyz, l.zxy);
    vec3 i2 = max(g.xyz, l.zxy);
    vec3 x1 = x0 - i1 + C.xxx;
    vec3 x2 = x0 - i2 + C.yyy;
    vec3 x3 = x0 - D.yyy;
    i = mod289(i);
    vec4 p = permute(permute(permute(
                 i.z + vec4(0.0, i1.z, i2.z, 1.0))
               + i.y + vec4(0.0, i1.y, i2.y, 1.0))
               + i.x + vec4(0.0, i1.x, i2.x, 1.0));
    float n_ = 0.142857142857;
    vec3 ns = n_ * D.wyz - D.xzx;
    vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
    vec4 x_ = floor(j * ns.z);
    vec4 y_ = floor(j - 7.0 * x_);
    vec4 x  = x_ * ns.x + ns.yyyy;
    vec4 y  = y_ * ns.x + ns.yyyy;
    vec4 h  = 1.0 - abs(x) - abs(y);
    vec4 b0 = vec4(x.xy, y.xy);
    vec4 b1 = vec4(x.zw, y.zw);
    vec4 s0 = floor(b0) * 2.0 + 1.0;
    vec4 s1 = floor(b1) * 2.0 + 1.0;
    vec4 sh = -step(h, vec4(0.0));
    vec4 a0 = b0.xzyw + s0.xzyw * sh.xxyy;
    vec4 a1 = b1.xzyw + s1.xzyw * sh.zzww;
    vec3 p0 = vec3(a0.xy, h.x);
    vec3 p1 = vec3(a0.zw, h.y);
    vec3 p2 = vec3(a1.xy, h.z);
    vec3 p3 = vec3(a1.zw, h.w);
    vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2,p2), dot(p3,p3)));
    p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
    vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
    m = m * m;
    return 42.0 * dot(m * m, vec4(dot(p0, x0), dot(p1, x1), dot(p2, x2), dot(p3, x3)));
  }

  void main() {
    // Two layers of noise for organic, fluid motion.
    float n1 = snoise(position * uNoiseFreq + vec3(uTime * 0.4));
    float n2 = snoise(position * (uNoiseFreq * 2.1) + vec3(uTime * 0.7));
    float displacement = (n1 * 0.75 + n2 * 0.25) * uNoiseAmp;

    vec3 displaced = position + normal * displacement;

    vDisplacement = displacement;
    vNormal = normalize(normalMatrix * normal);
    vPosition = displaced;

    gl_Position = projectionMatrix * modelViewMatrix * vec4(displaced, 1.0);
  }
`;

const fragmentShader = /* glsl */ `
  uniform float uTime;
  uniform vec3  uColorA;
  uniform vec3  uColorB;
  uniform vec3  uColorC;
  uniform float uGlow;

  varying vec3  vNormal;
  varying vec3  vPosition;
  varying float vDisplacement;

  void main() {
    float t = uTime * 0.25;

    // Iridescent mix — three colors swirled by position + time.
    float mA = 0.5 + 0.5 * sin(vPosition.x * 2.0 + vPosition.y * 1.3 + t);
    float mB = 0.5 + 0.5 * cos(vPosition.y * 1.7 - vPosition.z * 2.2 + t * 1.4);

    vec3 color = mix(uColorA, uColorB, mA);
    color = mix(color, uColorC, mB * 0.9);

    // Fresnel-like rim light: edges glow brighter.
    float rim = pow(1.0 - abs(vNormal.z), 2.0);
    color += rim * uGlow;

    // Bright spots on peaks (where displacement is positive).
    color += max(0.0, vDisplacement) * 1.5;

    gl_FragColor = vec4(color, 1.0);
  }
`;

function lerp(current: number, target: number, factor: number): number {
  return current + (target - current) * factor;
}

interface OrbProps {
  state: OrbState;
  /** Optional live audio amplitude (0..1) — when state is "speaking",
   *  we boost noise displacement and glow by this value each frame. */
  amplitudeRef?: React.MutableRefObject<number>;
}

export default function Orb({ state, amplitudeRef }: OrbProps) {
  const meshRef = useRef<THREE.Mesh>(null);
  const matRef = useRef<THREE.ShaderMaterial>(null);

  // Smoothed state-target values (lerped on each frame separately
  // from the audio-amp boost, so transitions stay smooth but audio
  // response is instant).
  const baseAmpRef = useRef(STATE_PARAMS.idle.noiseAmp);
  const baseGlowRef = useRef(STATE_PARAMS.idle.glow);

  const uniforms = useMemo(
    () => ({
      uTime:      { value: 0 },
      uNoiseAmp:  { value: STATE_PARAMS.idle.noiseAmp },
      uNoiseFreq: { value: STATE_PARAMS.idle.noiseFreq },
      uGlow:      { value: STATE_PARAMS.idle.glow },
      uColorA:    { value: new THREE.Color("#ff2d87") },
      uColorB:    { value: new THREE.Color("#19d6df") },
      uColorC:    { value: new THREE.Color("#9b4bff") },
    }),
    [],
  );

  useFrame((_, delta) => {
    const mat = matRef.current;
    const mesh = meshRef.current;
    if (!mat || !mesh) return;

    const target = STATE_PARAMS[state];
    const u = mat.uniforms;

    // Animate time at state-dependent speed.
    u.uTime.value += delta * target.speed;

    // Smoothly lerp the *base* parameters toward state targets.
    baseAmpRef.current = lerp(baseAmpRef.current, target.noiseAmp, 0.06);
    baseGlowRef.current = lerp(baseGlowRef.current, target.glow, 0.06);
    u.uNoiseFreq.value = lerp(u.uNoiseFreq.value, target.noiseFreq, 0.06);

    // Apply audio-amplitude boost only while speaking (instant response).
    const audioAmp = amplitudeRef?.current ?? 0;
    const ampBoost = state === "speaking" ? audioAmp * 0.55 : 0;
    const glowBoost = state === "speaking" ? audioAmp * 0.6 : 0;

    u.uNoiseAmp.value = baseAmpRef.current + ampBoost;
    u.uGlow.value = baseGlowRef.current + glowBoost;

    // Gentle rotation on all states.
    mesh.rotation.y += delta * 0.12;
    mesh.rotation.x += delta * 0.04;
  });

  return (
    <mesh ref={meshRef}>
      <icosahedronGeometry args={[1, 64]} />
      <shaderMaterial
        ref={matRef}
        uniforms={uniforms}
        vertexShader={vertexShader}
        fragmentShader={fragmentShader}
      />
    </mesh>
  );
}
