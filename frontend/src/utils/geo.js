// Best-effort GPS fix for transporter updates (event-based tracking). Never blocks.
export function getPosition(timeout = 4000) {
  return new Promise((resolve) => {
    if (!navigator.geolocation) return resolve(null);
    navigator.geolocation.getCurrentPosition(
      (p) => resolve({ latitude: p.coords.latitude.toFixed(6), longitude: p.coords.longitude.toFixed(6) }),
      () => resolve(null),
      { timeout, maximumAge: 60000 }
    );
  });
}
