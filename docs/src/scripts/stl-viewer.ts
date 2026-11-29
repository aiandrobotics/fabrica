import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js';

export interface StlViewerHandle {
  reset: () => void;
  destroy: () => void;
}

export function mountStlViewer(
  container: HTMLElement,
  url: string,
  onLoaded?: () => void,
  onError?: (err: unknown) => void,
): StlViewerHandle {
  const width = container.clientWidth || 640;
  const height = container.clientHeight || 400;

  const scene = new THREE.Scene();

  const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 5000);
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(width, height);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  container.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.enablePan = true;
  controls.enableZoom = true;
  controls.zoomSpeed = 1.15;

  // Three-point studio lighting for clear CAD edges
  scene.add(new THREE.AmbientLight(0xffffff, 0.75));
  const keyLight = new THREE.DirectionalLight(0xffffff, 1.35);
  keyLight.position.set(1.5, 2.2, 2.0);
  scene.add(keyLight);

  const fillLight = new THREE.DirectionalLight(0x9ec5ff, 0.55);
  fillLight.position.set(-2.0, 0.8, 1.0);
  scene.add(fillLight);

  const rimLight = new THREE.DirectionalLight(0xffffff, 0.45);
  rimLight.position.set(0.0, -1.5, -2.0);
  scene.add(rimLight);

  let mesh: THREE.Mesh | null = null;
  let defaultPos = new THREE.Vector3(160, 120, 160);
  let frameId = 0;
  let disposed = false;

  const loader = new STLLoader();
  loader.load(
    url,
    (geometry) => {
      if (disposed) {
        geometry.dispose();
        return;
      }
      geometry.computeVertexNormals();
      geometry.center();
      geometry.computeBoundingSphere();

      const material = new THREE.MeshStandardMaterial({
        color: 0x8b9dc3,
        metalness: 0.35,
        roughness: 0.38,
      });
      mesh = new THREE.Mesh(geometry, material);
      // Orient Z-up CAD models nicely toward the camera
      mesh.rotation.x = -Math.PI / 2;
      scene.add(mesh);

      const radius = geometry.boundingSphere?.radius ?? 80;
      const fovRad = (camera.fov * Math.PI) / 180;
      const dist = (radius / Math.sin(fovRad / 2)) * 1.35;
      defaultPos = new THREE.Vector3(dist * 0.65, dist * 0.5, dist * 0.75);
      camera.position.copy(defaultPos);
      camera.near = Math.max(0.1, dist * 0.01);
      camera.far = dist * 20;
      camera.updateProjectionMatrix();

      controls.target.set(0, 0, 0);
      controls.minDistance = radius * 0.4;
      controls.maxDistance = radius * 8;
      controls.update();

      onLoaded?.();
    },
    undefined,
    (err) => {
      if (!disposed) onError?.(err);
    },
  );

  const resizeObserver = new ResizeObserver(() => {
    if (disposed) return;
    const w = container.clientWidth;
    const h = container.clientHeight;
    if (w > 0 && h > 0) {
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    }
  });
  resizeObserver.observe(container);

  const animate = () => {
    if (disposed) return;
    frameId = requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
  };
  animate();

  return {
    reset() {
      camera.position.copy(defaultPos);
      controls.target.set(0, 0, 0);
      controls.update();
    },
    destroy() {
      disposed = true;
      cancelAnimationFrame(frameId);
      resizeObserver.disconnect();
      controls.dispose();
      if (mesh) {
        mesh.geometry.dispose();
        (mesh.material as THREE.Material).dispose();
      }
      renderer.dispose();
      renderer.domElement.remove();
    },
  };
}
