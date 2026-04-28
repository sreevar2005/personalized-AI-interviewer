import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

interface Props {
  count?: number;
  radius?: number;
  color?: string;
  size?: number;
  speed?: number;
}

/**
 * A drifting field of soft sparkles around the orb. Pure points geometry —
 * cheap and decorative. Runs at GPU-fast costs even at hundreds of points.
 */
export default function Particles({
  count = 140,
  radius = 6,
  color = "#a070ff",
  size = 0.06,
  speed = 0.15,
}: Props) {
  const ref = useRef<THREE.Points>(null);

  const { positions, phases } = useMemo(() => {
    const positions = new Float32Array(count * 3);
    const phases = new Float32Array(count);
    for (let i = 0; i < count; i++) {
      // Sphere-distributed cloud, hollow shell.
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      const r = radius * (0.6 + Math.random() * 0.4);
      positions[i * 3 + 0] = r * Math.sin(phi) * Math.cos(theta);
      positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
      positions[i * 3 + 2] = r * Math.cos(phi);
      phases[i] = Math.random() * Math.PI * 2;
    }
    return { positions, phases };
  }, [count, radius]);

  useFrame((_, delta) => {
    const points = ref.current;
    if (!points) return;
    points.rotation.y += delta * speed * 0.3;
    points.rotation.x += delta * speed * 0.1;

    // Gentle radial breathing, encoded into scale.
    const t = points.userData.t ?? 0;
    points.userData.t = t + delta;
    const s = 1 + Math.sin(t * 0.5) * 0.04;
    points.scale.setScalar(s);
  });

  return (
    <points ref={ref}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={count}
          array={positions}
          itemSize={3}
        />
        <bufferAttribute
          attach="attributes-phase"
          count={count}
          array={phases}
          itemSize={1}
        />
      </bufferGeometry>
      <pointsMaterial
        color={color}
        size={size}
        sizeAttenuation
        transparent
        opacity={0.85}
        depthWrite={false}
        blending={THREE.AdditiveBlending}
      />
    </points>
  );
}
