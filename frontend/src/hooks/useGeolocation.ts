import { useState } from "react";

export function useGeolocation() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const captureLocation = (): Promise<{ lat: number; lng: number } | null> => {
    setLoading(true);
    setError(null);
    return new Promise((resolve) => {
      if (!("geolocation" in navigator)) {
        setError("Geolocation is not supported by this browser. Pick a point on the map.");
        setLoading(false);
        resolve(null);
        return;
      }
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          setLoading(false);
          resolve({
            lat: Number(pos.coords.latitude.toFixed(6)),
            lng: Number(pos.coords.longitude.toFixed(6)),
          });
        },
        (err) => {
          setError(err.message || "Unable to fetch GPS location. Tap the map to choose coordinates.");
          setLoading(false);
          resolve(null);
        },
        { enableHighAccuracy: true, timeout: 10000 }
      );
    });
  };

  return { captureLocation, loading, error };
}
