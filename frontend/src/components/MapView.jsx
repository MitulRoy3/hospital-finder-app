import { useEffect, useMemo, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMapEvents } from 'react-leaflet'
import L from 'leaflet'
import MapController from './MapController'

import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'

delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
})

const accidentIcon = new L.Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
})

const hospitalIcon = new L.Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-green.png',
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
})

function ClickHandler({ onSelect }) {
  useMapEvents({
    click(event) {
      onSelect({ lat: event.latlng.lat, lng: event.latlng.lng })
    },
  })
  return null
}

export default function MapView({ hospitals, accident, route, dijkstraRoute, onMapClick }) {
  const center = useMemo(() => {
    if (accident) return [accident.lat, accident.lng]
    return [23.3321, 86.3651]
  }, [accident])

  const routeCoords = route?.map((p) => [p.lat, p.lng]) || []
  const dijkstraCoords = dijkstraRoute?.map((p) => [p.lat, p.lng]) || []

  return (
    <MapContainer center={center} zoom={13} style={{ height: '100%', width: '100%' }}>
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <ClickHandler onSelect={onMapClick} />
      <MapController accident={accident} route={route} />

      {hospitals.map((hospital) => (
        <Marker key={hospital.id} position={[hospital.lat, hospital.lng]} icon={hospitalIcon}>
          <Popup>{hospital.name}</Popup>
        </Marker>
      ))}

      {accident && (
        <Marker position={[accident.lat, accident.lng]} icon={accidentIcon}>
          <Popup>Accident Location</Popup>
        </Marker>
      )}

      {routeCoords.length > 1 && (
        <Polyline positions={routeCoords} color="#2563eb" weight={5} opacity={0.9} />
      )}

      {dijkstraCoords.length > 1 && (
        <Polyline positions={dijkstraCoords} color="#f97316" weight={3} dashArray="8 8" opacity={0.8} />
      )}
    </MapContainer>
  )
}
