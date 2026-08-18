export default function ControlPanel({
  health,
  loading,
  error,
  algorithm,
  setAlgorithm,
  routeResult,
  onSimulate,
  onFindRoute,
  accident,
}) {
  return (
    <aside className="panel">
      <header>
        <h1>Nearest Hospital Finder</h1>
        <p className="subtitle">Emergency routing for Purulia via Ant Colony Optimization</p>
      </header>

      {health && (
        <section className="card">
          <h2>Network Status</h2>
          <ul>
            <li><strong>Area:</strong> {health.place_name}</li>
            <li><strong>Hospitals:</strong> {health.hospital_count}</li>
            <li><strong>Road nodes:</strong> {health.node_count.toLocaleString()}</li>
          </ul>
        </section>
      )}

      <section className="card">
        <h2>Controls</h2>
        <label>
          Algorithm
          <select value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
            <option value="aco">Ant Colony Optimization (ACO)</option>
            <option value="dijkstra">Dijkstra (baseline)</option>
          </select>
        </label>
        <div className="button-row">
          <button type="button" onClick={onSimulate} disabled={loading}>
            Simulate Worst-Case Accident
          </button>
          <button type="button" onClick={onFindRoute} disabled={loading || !accident}>
            Find Optimized Route
          </button>
        </div>
        <p className="hint">Click anywhere on the map to set an accident location.</p>
      </section>

      {accident && (
        <section className="card">
          <h2>Accident Location</h2>
          <p>{accident.lat.toFixed(5)}, {accident.lng.toFixed(5)}</p>
        </section>
      )}

      {routeResult && (
        <section className="card">
          <h2>Route Result</h2>
          <p><strong>Nearest hospital:</strong> {routeResult.nearest_hospital.name}</p>
          <p><strong>Algorithm:</strong> {routeResult.metrics.algorithm.toUpperCase()}</p>
          <p><strong>Distance:</strong> {(routeResult.metrics.distance_meters / 1000).toFixed(2)} km</p>
          <p><strong>Computation:</strong> {routeResult.metrics.computation_time_ms.toFixed(0)} ms</p>
          {routeResult.dijkstra_distance_meters != null && routeResult.metrics.algorithm === 'aco' && (
            <p><strong>Dijkstra baseline:</strong> {(routeResult.dijkstra_distance_meters / 1000).toFixed(2)} km</p>
          )}
        </section>
      )}

      {error && <div className="error">{error}</div>}
      {loading && <div className="loading">Computing route...</div>}

      <section className="legend card">
        <h2>Legend</h2>
        <p><span className="dot red" /> Accident location</p>
        <p><span className="dot green" /> Hospital</p>
        <p><span className="line blue" /> ACO optimized route</p>
        <p><span className="line orange" /> Dijkstra comparison</p>
      </section>
    </aside>
  )
}
