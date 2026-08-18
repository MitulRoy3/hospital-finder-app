import { useEffect } from 'react'
import { useMap } from 'react-leaflet'

export default function MapController({ accident, route }) {
  const map = useMap()

  useEffect(() => {
    if (!accident) return
    const points = [[accident.lat, accident.lng]]
    if (route?.length) {
      route.forEach((p) => points.push([p.lat, p.lng]))
    }
    if (points.length === 1) {
      map.setView(points[0], 13)
      return
    }
    map.fitBounds(points, { padding: [40, 40] })
  }, [accident, route, map])

  return null
}
