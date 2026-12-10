import React from "react";
import { Circle, MapContainer, Marker, Popup, TileLayer, useMapEvents } from "react-leaflet";
import L from "leaflet";
import { HotspotCell, ReportSummary } from "../../types";
import { CATEGORY_LABELS, STATUS_LABELS } from "../../utils/formatters";

// Fix default marker icon paths for bundled Vite builds
const defaultIcon = L.icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});
L.Marker.prototype.options.icon = defaultIcon;

interface IssueMapProps {
  center?: [number, number];
  zoom?: number;
  reports?: ReportSummary[];
  hotspots?: HotspotCell[];
  selectedPoint?: [number, number] | null;
  onSelectPoint?: (lat: number, lng: number) => void;
  heightClass?: string;
}

const ClickHandler: React.FC<{ onSelect: (lat: number, lng: number) => void }> = ({ onSelect }) => {
  useMapEvents({
    click(e) {
      onSelect(Number(e.latlng.lat.toFixed(6)), Number(e.latlng.lng.toFixed(6)));
    },
  });
  return null;
};

export const IssueMap: React.FC<IssueMapProps> = ({
  center = [13.0827, 80.2707], // Chennai default center
  zoom = 12,
  reports = [],
  hotspots = [],
  selectedPoint = null,
  onSelectPoint,
  heightClass = "h-80",
}) => {
  return (
    <div className={`w-full ${heightClass} rounded-xl overflow-hidden border border-slate-200 z-0`}>
      <MapContainer center={center} zoom={zoom} className="w-full h-full">
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {onSelectPoint && <ClickHandler onSelect={onSelectPoint} />}

        {selectedPoint && (
          <Marker position={selectedPoint}>
            <Popup>Selected issue location ({selectedPoint[0]}, {selectedPoint[1]})</Popup>
          </Marker>
        )}

        {reports.map((r) => (
          <Marker key={r.id} position={[r.latitude, r.longitude]}>
            <Popup>
              <div className="text-xs space-y-1">
                <p className="font-semibold text-slate-900">{r.title}</p>
                <p className="text-slate-600">{CATEGORY_LABELS[r.category]}</p>
                <p className="font-medium text-civic-700">Status: {STATUS_LABELS[r.status]}</p>
                {r.coordinates_coarsened && (
                  <p className="text-[11px] text-slate-400">Coarsened public pin for privacy</p>
                )}
              </div>
            </Popup>
          </Marker>
        ))}

        {hotspots.map((cell) => (
          <Circle
            key={cell.cell_id}
            center={[cell.center_lat, cell.center_lng]}
            radius={450}
            pathOptions={{
              color: cell.is_anomaly ? "#dc2626" : "#2563eb",
              fillColor: cell.is_anomaly ? "#ef4444" : "#3b82f6",
              fillOpacity: 0.28,
            }}
          >
            <Popup>
              <div className="text-xs space-y-1">
                <p className="font-semibold">
                  {cell.is_anomaly ? "Anomaly Alert Hotspot" : "Active Issue Cluster"}
                </p>
                <p>Reports (7d): {cell.report_count}</p>
                <p>Primary Category: {cell.dominant_category}</p>
                <p>Z-Score: {cell.anomaly_z_score}</p>
              </div>
            </Popup>
          </Circle>
        ))}
      </MapContainer>
    </div>
  );
};
