import { useEffect, useRef, useState } from "react";
import type { Viewer } from "cesium";
import {
  useData,
  level,
  type Layer,
  type Place,
  type XY,
  type Quake,
  type Shape,
} from "../api";
import { contains, borders } from "./geometry";
import type { Camera } from "../view";
declare const Cesium: typeof import("cesium");
export type Controls = {
  fly: (target: XY, height?: number) => void;
  zoom: (factor: number) => void;
  home: () => void;
};
type Props = {
  controls: React.RefObject<Controls | null>;
  initial?: Camera;
  events: Quake[];
  selected: string;
  country?: Place;
  outline: boolean;
  raster?: Layer;
  period: string;
  opacity: number;
  lines: XY[][];
  parties: string[];
  isRoute: boolean;
  onChange: (cam: Camera, bbox: string) => void;
  onEvent: (id: string) => void;
  onPlace: (ids: string[]) => void;
  onSample: (p: XY) => void;
  onVisible: (ids: string[] | null) => void;
};
const labels: [string, number, number][] = [
  ["CHINA", 105, 34],
  ["INDIA", 78, 21],
  ["AUSTRALIA", 134, -25],
  ["MONGOLIA", 103, 47],
  ["JAPAN", 140, 38],
  ["INDONESIA", 114, -2],
  ["PHILIPPINES", 122, 14],
  ["MALAYSIA", 102, 4],
  ["THAILAND", 101, 16],
  ["RUSSIA", 94, 59],
  ["BRAZIL", -52, -10],
  ["ARGENTINA", -65, -39],
  ["UNITED STATES", -100, 38],
  ["CANADA", -106, 58],
  ["PACIFIC OCEAN", 158, 13],
  ["INDIAN OCEAN", 83, -20],
  ["ATLANTIC OCEAN", -30, 12],
  ["AFRICA", 20, 9],
  ["EUROPE", 18, 51],
];
const center: XY = [118, 0];
const toXYZ = ([x, y]: XY) => Cesium.Cartesian3.fromDegrees(x, y);
function stars(c: HTMLCanvasElement) {
  const ctx = c.getContext("2d")!;
  c.width = window.innerWidth;
  c.height = window.innerHeight;
  let seed = 674;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < (c.width * c.height) / 600; i++) {
    const r = rand() ** 6;
    ctx.fillStyle = "rgba(178,213,255," + (0.12 + rand() * 0.6) + ")";
    ctx.beginPath();
    ctx.arc(
      rand() * c.width,
      rand() * c.height,
      0.28 + r * 0.67,
      0,
      Math.PI * 2,
    );
    ctx.fill();
  }
}
export function Globe(p: Props) {
  const ref = useRef<HTMLDivElement>(null),
    overlay = useRef<HTMLDivElement>(null),
    sky = useRef<HTMLCanvasElement>(null);
  const [viewer, setViewer] = useState<Viewer>();
  const [failed, fail] = useState(false);
  const { data: shapes } = useData<Record<string, Shape>>(
    "boundaries/ne-5.1.1",
  );
  const props = useRef(p);
  props.current = p;
  const rasterRef = useRef<import("cesium").ImageryLayer | null>(null);
  const outlines = useRef(shapes);
  outlines.current = shapes;
  useEffect(() => {
    stars(sky.current!);
    const resize = () => stars(sky.current!);
    window.addEventListener("resize", resize);
    let v: Viewer | undefined;
    try {
      const C = Cesium;
      const globe = new C.Viewer(ref.current!, {
        baseLayer: false,
        baseLayerPicker: false,
        geocoder: false,
        animation: false,
        timeline: false,
        homeButton: false,
        sceneModePicker: false,
        fullscreenButton: false,
        infoBox: false,
        selectionIndicator: false,
        navigationHelpButton: false,
        skyBox: false,
        skyAtmosphere: false,
        scene3DOnly: true,
        requestRenderMode: true,
        maximumRenderTimeChange: Infinity,
        contextOptions: { webgl: { alpha: true } },
        showRenderLoopErrors: false,
      });
      v = globe;
      const { camera, scene } = globe;
      scene.backgroundColor = C.Color.TRANSPARENT;
      scene.globe.baseColor = C.Color.fromCssColorString("#0c2845");
      scene.globe.showGroundAtmosphere = false;
      scene.highDynamicRange = false;
      scene.fog.enabled = false;
      scene.screenSpaceCameraController.minimumZoomDistance = 120000;
      scene.screenSpaceCameraController.maximumZoomDistance = 48000000;
      scene.screenSpaceCameraController.enableTilt = false;
      scene.sun = undefined;
      scene.moon = undefined;
      scene.renderError.addEventListener((_: unknown, e: unknown) => {
        console.error(e);
        fail(true);
        props.current.onVisible(null);
      });
      const base = C.ImageryLayer.fromProviderAsync(
        C.SingleTileImageryProvider.fromUrl("/earth.jpg"),
      );
      base.saturation = 1.06;
      base.brightness = 1.14;
      base.contrast = 1.01;
      globe.imageryLayers.add(base);
      const height = () => {
        const rect = ref.current!.getBoundingClientRect();
        const width = rect.width,
          h = rect.height;
        const diameter = Math.min(
          h * 0.91,
          width > 1030 ? width - 645 : width > 760 ? width - 380 : width * 0.95,
        );
        const focal = Math.max(width, h) / 2 / Math.tan(Math.PI / 6);
        return 6378137 * (Math.hypot(focal / (diameter / 2), 1) - 1);
      };
      const fly = (xy: XY, z = height()) =>
        camera.flyTo({
          destination: C.Cartesian3.fromDegrees(...xy, z),
          duration: matchMedia("(prefers-reduced-motion:reduce)").matches
            ? 0
            : 0.86,
        });
      p.controls.current = {
        fly,
        zoom: (f) => {
          camera.zoomIn(camera.positionCartographic.height * f);
          scene.requestRender();
        },
        home: () => fly(center),
      };
      const [x, y, z, heading, pitch] = p.initial ?? [
        ...center,
        height(),
        0,
        -Math.PI / 2,
      ];
      camera.setView({
        destination: C.Cartesian3.fromDegrees(x, y, z),
        orientation: { heading, pitch, roll: 0 },
      });
      const degrees = (r: number) => +C.Math.toDegrees(r).toFixed(5);
      const rim =
        ref.current!.parentElement!.querySelector<HTMLElement>(".rim")!;
      scene.postRender.addEventListener(() => {
        const distance = C.Cartesian3.magnitude(camera.positionWC);
        const focal =
          Math.max(scene.canvas.clientWidth, scene.canvas.clientHeight) *
          0.8660254;
        const r =
          focal / Math.sqrt(Math.max(0.0001, (distance / 6378137) ** 2 - 1));
        rim.style.width = r * 2 + "px";
        rim.style.height = r * 1.995 + "px";
      });
      const report = () => {
        const pos = camera.positionCartographic,
          box = camera.computeViewRectangle();
        props.current.onChange(
          [
            degrees(pos.longitude),
            degrees(pos.latitude),
            Math.round(pos.height),
            +camera.heading.toFixed(6),
            +camera.pitch.toFixed(6),
          ],
          box
            ? [box.west, box.south, box.east, box.north].map(degrees).join(",")
            : "-180,-90,180,90",
        );
      };
      camera.moveEnd.addEventListener(report);
      report();
      const handler = globe.screenSpaceEventHandler;
      handler.removeInputAction(C.ScreenSpaceEventType.LEFT_DOUBLE_CLICK);
      handler.setInputAction(
        ({ position }: { position: import("cesium").Cartesian2 }) => {
          const hit = camera.pickEllipsoid(position);
          if (!hit) return;
          const loc = C.Cartographic.fromCartesian(hit);
          const xy: XY = [degrees(loc.longitude), degrees(loc.latitude)];
          if (props.current.raster) props.current.onSample(xy);
          else if (outlines.current) {
            const ids = Object.keys(outlines.current).filter((k) =>
              contains(outlines.current![k], xy),
            );
            if (ids.length) props.current.onPlace(ids);
          }
        },
        C.ScreenSpaceEventType.LEFT_CLICK,
      );
      setViewer(globe);
    } catch (error) {
      console.warn(error);
      fail(true);
    }
    return () => {
      window.removeEventListener("resize", resize);
      p.controls.current = null;
      if (v && !v.isDestroyed()) v.destroy();
    };
  }, []);
  const parties = p.parties.join(",");
  useEffect(() => {
    if (!viewer || !shapes) return;
    const map = borders(
      shapes,
      p.outline && !p.raster ? p.country?.id || "" : "",
      p.parties,
    );
    const layer = Cesium.ImageryLayer.fromProviderAsync(
      Cesium.SingleTileImageryProvider.fromUrl(map.toDataURL()),
    );
    viewer.imageryLayers.add(layer);
    viewer.scene.requestRender();
    return () => {
      if (!viewer.isDestroyed()) viewer.imageryLayers.remove(layer);
    };
  }, [viewer, shapes, p.country?.id, p.outline, parties, p.raster?.id]);
  useEffect(() => {
    if (!viewer || !p.raster?.tiles) return;
    const provider = new Cesium.UrlTemplateImageryProvider({
      url: p.raster.tiles.replace("{period}", p.period),
      maximumLevel: p.raster.max_zoom,
      tilingScheme: new Cesium.GeographicTilingScheme(),
    });
    const layer = viewer.imageryLayers.addImageryProvider(provider);
    rasterRef.current = layer;
    layer.alpha = p.opacity / 100;
    viewer.scene.requestRender();
    return () => {
      if (!viewer.isDestroyed()) viewer.imageryLayers.remove(layer);
    };
  }, [viewer, p.raster?.tiles, p.period, shapes, p.country?.id, p.outline]);
  useEffect(() => {
    if (viewer && p.raster && rasterRef.current) {
      rasterRef.current.alpha = p.opacity / 100;
      viewer.scene.requestRender();
    }
  }, [viewer, p.opacity]);
  const paths = JSON.stringify(p.lines);
  useEffect(() => {
    if (!viewer) return;
    const entities = p.lines.map((path) =>
      viewer.entities.add({
        polyline: {
          positions: path.map(toXYZ),
          width: p.isRoute ? 4 : 2,
          material: Cesium.Color.fromCssColorString(
            p.isRoute ? "#ffe36f" : "#56f9de",
          ),
          arcType: Cesium.ArcType.GEODESIC,
        },
      }),
    );
    viewer.scene.requestRender();
    return () => {
      if (!viewer.isDestroyed())
        entities.forEach((e) => viewer.entities.remove(e));
    };
  }, [viewer, paths, p.isRoute]);
  useEffect(() => {
    if (!viewer || !overlay.current) return;
    const { scene, camera } = viewer,
      C = Cesium;
    const items = Array.from(overlay.current.children).map((node) => {
      const el = node as HTMLElement;
      return {
        el,
        pt: toXYZ([Number(el.dataset.x), Number(el.dataset.y)]),
        id: el.dataset.event,
      };
    });
    let last = "?";
    const update = () => {
      const visible: string[] = [],
        used: { x: number; y: number }[] = [];
      const left =
        document.querySelector("aside.left")!.getBoundingClientRect().right +
        28;
      const right =
        document.querySelector("aside.right")!.getBoundingClientRect().left +
        28;
      for (const { el, pt, id } of items) {
        const difference = C.Cartesian3.subtract(
          camera.positionWC,
          pt,
          new C.Cartesian3(),
        );
        const xy =
          C.Cartesian3.dot(pt, difference) > 0 &&
          C.SceneTransforms.worldToWindowCoordinates(scene, pt);
        const shown =
          xy &&
          xy.x > 0 &&
          xy.y > 0 &&
          xy.x < scene.canvas.clientWidth &&
          xy.y < scene.canvas.clientHeight;
        const uncovered =
          shown && (window.innerWidth <= 1030 || (xy.x > left && xy.x < right));
        if (uncovered && id) visible.push(id);
        const spaced =
          uncovered &&
          (!id ||
            id === props.current.selected ||
            !used.some((k) => Math.hypot(k.x - xy.x, k.y - xy.y) < 18));
        el.hidden = !spaced;
        if (spaced) {
          el.style.left = xy.x + "px";
          el.style.top = xy.y + "px";
          if (id) used.push(xy);
        }
      }
      if (last !== visible.join(",")) {
        last = visible.join(",");
        props.current.onVisible(visible);
      }
    };
    update();
    return scene.postRender.addEventListener(update);
  }, [viewer, p.events, p.selected, p.country?.name]);
  return (
    <div className="space">
      <canvas className="stars" ref={sky} />
      <div className="viewer" ref={ref} />
      <div className="rim" />
      {failed ? (
        <div className="fallback">
          3D view unavailable. Use country search and the event list.
        </div>
      ) : (
        <div ref={overlay} className="points">
          {labels.map(([title, x, y]) => (
            <span
              key={title}
              data-x={x}
              data-y={y}
              className={
                "map-label " +
                (title.includes("OCEAN") ? "ocean " : "") +
                (p.country?.name.toUpperCase() === title ? "active" : "")
              }
            >
              {title}
            </span>
          ))}
          {p.events.map(
            ({
              properties: q,
              id,
              geometry: {
                coordinates: [x, y],
              },
            }) => (
              <button
                type="button"
                key={id}
                className={
                  "pin " +
                  level(q.magnitude) +
                  (p.selected === id ? " chosen" : "")
                }
                data-event={id}
                data-x={x}
                data-y={y}
                onClick={() => p.onEvent(id)}
                aria-label={q.place}
                title={(q.magnitude ? "M" + q.magnitude + " · " : "") + q.place}
              >
                <i />
              </button>
            ),
          )}
        </div>
      )}
    </div>
  );
}
