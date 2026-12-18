import React, { useEffect, useRef, useState } from 'react';
import { RotateCcw, ZoomIn, ZoomOut } from 'lucide-react';

type Point = { x: number; y: number };
type View = Point & { scale: number };
interface Props { src: string; alt: string; onPrevious: () => void; onNext: () => void; }
const initialView: View = { scale: 1, x: 0, y: 0 };

export function VehiclePhotoViewer({ src, alt, onPrevious, onNext }: Props) {
  const [view, setView] = useState<View>(initialView);
  const current = useRef<View>(initialView);
  const stage = useRef<HTMLDivElement>(null);
  const image = useRef<HTMLImageElement>(null);
  const pointers = useRef(new Map<number, Point>());
  const lastPointerType = useRef('mouse');
  const gesture = useRef({ start: { x: 0, y: 0 }, last: { x: 0, y: 0 }, multi: false, moved: false });
  const lastTap = useRef({ time: 0, x: 0, y: 0 });

  const update = (next: View) => {
    const scale = Math.min(6, Math.max(1, next.scale));
    const bounds = stage.current?.getBoundingClientRect();
    const photo = image.current;
    let maxX = 0, maxY = 0;
    if (bounds && photo?.naturalWidth && photo.naturalHeight) {
      const fit = Math.min(bounds.width / photo.naturalWidth, bounds.height / photo.naturalHeight);
      maxX = Math.max(0, (photo.naturalWidth * fit * scale - bounds.width) / 2);
      maxY = Math.max(0, (photo.naturalHeight * fit * scale - bounds.height) / 2);
    }
    current.current = { scale, x: Math.max(-maxX, Math.min(maxX, next.x)), y: Math.max(-maxY, Math.min(maxY, next.y)) };
    setView(current.current);
  };
  const zoom = (scale: number, point?: Point) => {
    const rect = stage.current?.getBoundingClientRect();
    const previous = current.current;
    const ratio = Math.min(6, Math.max(1, scale)) / previous.scale;
    const anchor = point && rect ? { x: point.x - rect.left - rect.width / 2, y: point.y - rect.top - rect.height / 2 } : { x: 0, y: 0 };
    update({ scale, x: anchor.x - (anchor.x - previous.x) * ratio, y: anchor.y - (anchor.y - previous.y) * ratio });
  };
  useEffect(() => {
    update(initialView);
    pointers.current.clear();
    lastTap.current.time = 0;
  }, [src]);
  useEffect(() => {
    const element = stage.current;
    const wheel = (event: WheelEvent) => {
      event.preventDefault();
      const delta = event.deltaY * (event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? element?.clientHeight || 800 : 1);
      zoom(current.current.scale * Math.exp(-delta * 0.002), { x: event.clientX, y: event.clientY });
    };
    const resize = new ResizeObserver(() => update(current.current));
    if (element) { element.addEventListener('wheel', wheel, { passive: false }); resize.observe(element); }
    const keyboard = (event: KeyboardEvent) => {
      if (['+', '=', '-', '0'].includes(event.key)) {
        event.preventDefault();
        zoom(event.key === '0' ? 1 : current.current.scale + (event.key === '-' ? -0.5 : 0.5));
      }
    };
    document.addEventListener('keydown', keyboard);
    return () => { element?.removeEventListener('wheel', wheel); resize.disconnect(); document.removeEventListener('keydown', keyboard); };
  }, []);

  const down = (event: React.PointerEvent<HTMLDivElement>) => {
    if (event.pointerType === 'mouse' && event.button !== 0) return;
    lastPointerType.current = event.pointerType;
    const point = { x: event.clientX, y: event.clientY };
    pointers.current.set(event.pointerId, point);
    event.currentTarget.setPointerCapture(event.pointerId);
    if (pointers.current.size === 1) gesture.current = { start: point, last: point, multi: false, moved: false };
    else { gesture.current.multi = true; lastTap.current.time = 0; }
  };
  const move = (event: React.PointerEvent<HTMLDivElement>) => {
    if (!pointers.current.has(event.pointerId)) return;
    const before = [...pointers.current.values()];
    const point = { x: event.clientX, y: event.clientY };
    pointers.current.set(event.pointerId, point);
    const after = [...pointers.current.values()];
    if (Math.hypot(point.x - gesture.current.start.x, point.y - gesture.current.start.y) > 8) gesture.current.moved = true;
    if (before.length >= 2) {
      const distance = (points: Point[]) => Math.hypot(points[0].x - points[1].x, points[0].y - points[1].y);
      const midpoint = (points: Point[]) => ({ x: (points[0].x + points[1].x) / 2, y: (points[0].y + points[1].y) / 2 });
      const oldCenter = midpoint(before), center = midpoint(after);
      zoom(current.current.scale * distance(after) / Math.max(1, distance(before)), oldCenter);
      update({ ...current.current, x: current.current.x + center.x - oldCenter.x, y: current.current.y + center.y - oldCenter.y });
    } else if (current.current.scale > 1) {
      update({ ...current.current, x: current.current.x + point.x - gesture.current.last.x, y: current.current.y + point.y - gesture.current.last.y });
    }
    gesture.current.last = point;
  };
  const up = (event: React.PointerEvent<HTMLDivElement>) => {
    if (!pointers.current.delete(event.pointerId)) return;
    if (pointers.current.size) {
      gesture.current.last = [...pointers.current.values()][0];
      return;
    }
    const { start, multi, moved } = gesture.current;
    const dx = event.clientX - start.x, dy = event.clientY - start.y;
    if (multi) return;
    if (event.pointerType !== 'mouse' && current.current.scale === 1 && Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.3) {
      if (dx < 0) onNext(); else onPrevious();
      lastTap.current.time = 0;
    } else if (event.pointerType !== 'mouse' && !moved) {
      const now = Date.now(), tap = lastTap.current;
      if (now - tap.time < 300 && Math.hypot(event.clientX - tap.x, event.clientY - tap.y) < 30) {
        zoom(current.current.scale > 1 ? 1 : 3, { x: event.clientX, y: event.clientY });
        lastTap.current.time = 0;
      } else lastTap.current = { time: now, x: event.clientX, y: event.clientY };
    }
  };
  return <div className="flex h-full w-full min-h-0 flex-col">
    <div ref={stage} data-testid="vehicle-photo-stage" onPointerDown={down} onPointerMove={move} onPointerUp={up}
      onPointerCancel={() => { pointers.current.clear(); gesture.current.multi = true; lastTap.current.time = 0; }}
      onLostPointerCapture={event => { pointers.current.delete(event.pointerId); }}
      onDoubleClick={event => { if (lastPointerType.current === 'mouse') zoom(current.current.scale > 1 ? 1 : 3, { x: event.clientX, y: event.clientY }); }}
      className="relative min-h-0 flex-1 overflow-hidden select-none" style={{ touchAction: 'none', cursor: view.scale > 1 ? 'grab' : 'zoom-in' }}>
      <img ref={image} src={src} alt={alt} draggable={false} onLoad={() => update(current.current)} className="h-full w-full object-contain pointer-events-none" referrerPolicy="no-referrer"
        style={{ transform: `translate(${view.x}px, ${view.y}px) scale(${view.scale})`, transformOrigin: 'center' }} />
    </div>
    <div className="flex shrink-0 items-center justify-center gap-3 p-2">
      <button type="button" aria-label="Reducir zoom" disabled={view.scale <= 1} onClick={() => zoom(current.current.scale - 0.5)} className="rounded-full bg-slate-800 p-3 disabled:opacity-40"><ZoomOut className="h-5 w-5" /></button>
      <output aria-label="Nivel de zoom" className="w-16 text-center text-sm tabular-nums">{Math.round(view.scale * 100)}%</output>
      <button type="button" aria-label="Aumentar zoom" disabled={view.scale >= 6} onClick={() => zoom(current.current.scale + 0.5)} className="rounded-full bg-slate-800 p-3 disabled:opacity-40"><ZoomIn className="h-5 w-5" /></button>
      <button type="button" aria-label="Restablecer zoom" onClick={() => update(initialView)} className="rounded-full bg-slate-800 p-3"><RotateCcw className="h-5 w-5" /></button>
    </div>
  </div>;
}
