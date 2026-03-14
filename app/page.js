'use client'
import { useState, useEffect } from 'react'
import { supabase } from '../lib/supabase'
import { Activity, AlertTriangle, CheckCircle, 
         Clock, Wrench, Zap, thermometer } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, 
         CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function Dashboard() {
  const [anomalies, setAnomalies] = useState([])
  const [workOrders, setWorkOrders] = useState([])
  const [sensorData, setSensorData] = useState([])
  const [stats, setStats] = useState({
    total: 0, open: 0, resolved: 0, critical: 0
  })
  const [loading, setLoading] = useState(true)
  const [lastUpdate, setLastUpdate] = useState(new Date())

  useEffect(() => {
    fetchAllData()

    // Real-time subscription
    const anomalyChannel = supabase
      .channel('anomalies-realtime')
      .on('postgres_changes', {
        event: 'INSERT',
        schema: 'public',
        table: 'anomalies'
      }, (payload) => {
        setAnomalies(prev => [payload.new, ...prev])
        setLastUpdate(new Date())
        // Browser notification
        if (Notification.permission === 'granted') {
          new Notification('🚨 New Anomaly Detected!', {
            body: `${payload.new.machine_name} — ${payload.new.sensor_type}`
          })
        }
      })
      .subscribe()

    const sensorChannel = supabase
      .channel('sensors-realtime')
      .on('postgres_changes', {
        event: 'INSERT',
        schema: 'public',
        table: 'sensor_readings'
      }, (payload) => {
        setSensorData(prev => [...prev.slice(-19), {
          time: new Date(payload.new.timestamp).toLocaleTimeString(),
          value: payload.new.value,
          type: payload.new.sensor_type
        }])
        setLastUpdate(new Date())
      })
      .subscribe()

    // Request notification permission
    if (Notification.permission === 'default') {
      Notification.requestPermission()
    }

    return () => {
      supabase.removeChannel(anomalyChannel)
      supabase.removeChannel(sensorChannel)
    }
  }, [])

  async function fetchAllData() {
    setLoading(true)
    try {
      // Anomalies fetch karo
      const { data: anomalyData } = await supabase
        .from('anomalies')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(10)

      // Work orders fetch karo
      const { data: workOrderData } = await supabase
        .from('work_orders')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(10)

      // Recent sensor readings
      const { data: sensorReadings } = await supabase
        .from('sensor_readings')
        .select('*')
        .eq('machine_id', 'MOTOR-04')
        .eq('sensor_type', 'vibration')
        .order('timestamp', { ascending: false })
        .limit(20)

      if (anomalyData) {
        setAnomalies(anomalyData)
        setStats({
          total: anomalyData.length,
          open: anomalyData.filter(a => a.status === 'open').length,
          resolved: anomalyData.filter(a => a.status === 'resolved').length,
          critical: anomalyData.filter(a => a.severity === 'critical').length
        })
      }
      if (workOrderData) setWorkOrders(workOrderData)
      if (sensorReadings) {
        setSensorData(sensorReadings.reverse().map(r => ({
          time: new Date(r.timestamp).toLocaleTimeString(),
          value: r.value,
          type: r.sensor_type
        })))
      }
    } catch (err) {
      console.error('Error fetching data:', err)
    }
    setLoading(false)
  }

  const severityColor = {
    low: 'bg-yellow-500',
    medium: 'bg-orange-500',
    high: 'bg-red-500',
    critical: 'bg-red-700 animate-pulse'
  }

  const severityBadge = {
    low: 'bg-yellow-100 text-yellow-800 border border-yellow-300',
    medium: 'bg-orange-100 text-orange-800 border border-orange-300',
    high: 'bg-red-100 text-red-800 border border-red-300',
    critical: 'bg-red-200 text-red-900 border border-red-500 animate-pulse'
  }

  const urgencyColor = {
    immediate: 'text-red-600 font-bold',
    within_24h: 'text-orange-600 font-semibold',
    within_week: 'text-yellow-600'
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-950 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent 
                          rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-white text-xl">Loading Digital Twin Dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-950 text-white p-6">
      
      {/* Header */}
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <span className="text-blue-400">⚙️</span>
            Digital Twin — Maintenance Dashboard
          </h1>
          <p className="text-gray-400 mt-1">
            AI-Powered Industrial IoT Monitoring
          </p>
        </div>
        <div className="text-right">
          <div className="flex items-center gap-2 text-green-400">
            <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            <span className="text-sm">Live</span>
          </div>
          <p className="text-gray-500 text-xs mt-1">
            Last update: {lastUpdate.toLocaleTimeString()}
          </p>
          <button
            onClick={fetchAllData}
            className="mt-2 text-xs bg-blue-600 hover:bg-blue-700 
                       px-3 py-1 rounded-full transition"
          >
            🔄 Refresh
          </button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-gray-800 rounded-xl p-5 border border-gray-700">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-400 text-sm">Total Anomalies</p>
              <p className="text-3xl font-bold text-white mt-1">{stats.total}</p>
            </div>
            <AlertTriangle className="text-yellow-400 w-8 h-8" />
          </div>
        </div>

        <div className="bg-gray-800 rounded-xl p-5 border border-gray-700">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-400 text-sm">Open Issues</p>
              <p className="text-3xl font-bold text-orange-400 mt-1">{stats.open}</p>
            </div>
            <Clock className="text-orange-400 w-8 h-8" />
          </div>
        </div>

        <div className="bg-gray-800 rounded-xl p-5 border border-gray-700">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-400 text-sm">Resolved</p>
              <p className="text-3xl font-bold text-green-400 mt-1">{stats.resolved}</p>
            </div>
            <CheckCircle className="text-green-400 w-8 h-8" />
          </div>
        </div>

        <div className="bg-gray-800 rounded-xl p-5 border border-gray-700">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-400 text-sm">Critical</p>
              <p className="text-3xl font-bold text-red-400 mt-1">{stats.critical}</p>
            </div>
            <Zap className="text-red-400 w-8 h-8" />
          </div>
        </div>
      </div>

      {/* Machine Status */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4 text-gray-200">
          🏭 Machine Status
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {['MOTOR-01', 'MOTOR-02', 'MOTOR-03', 'MOTOR-04'].map(id => {
            const hasAnomaly = anomalies.some(
              a => a.machine_id === id && a.status === 'open'
            )
            return (
              <div key={id}
                className={`rounded-xl p-4 border ${
                  hasAnomaly
                    ? 'bg-red-900/30 border-red-500'
                    : 'bg-gray-800 border-gray-700'
                }`}>
                <div className="flex justify-between items-center mb-2">
                  <span className="font-semibold text-sm">{id}</span>
                  <div className={`w-3 h-3 rounded-full ${
                    hasAnomaly
                      ? 'bg-red-500 animate-pulse'
                      : 'bg-green-400'
                  }`} />
                </div>
                <p className="text-gray-400 text-xs">Fan Motor</p>
                <p className={`text-sm font-bold mt-1 ${
                  hasAnomaly ? 'text-red-400' : 'text-green-400'
                }`}>
                  {hasAnomaly ? '⚠️ ANOMALY' : '✅ NORMAL'}
                </p>
              </div>
            )
          })}
        </div>
      </div>

      {/* Vibration Chart */}
      <div className="bg-gray-800 rounded-xl p-6 border border-gray-700 mb-8">
        <h2 className="text-xl font-semibold mb-4 text-gray-200">
          📈 MOTOR-04 Vibration History (mm/s)
        </h2>
        {sensorData.length > 0 ? (
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={sensorData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis
                dataKey="time"
                stroke="#9CA3AF"
                tick={{ fontSize: 11 }}
              />
              <YAxis
                stroke="#9CA3AF"
                tick={{ fontSize: 11 }}
                domain={['auto', 'auto']}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1F2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                  color: 'white'
                }}
              />
              {/* Normal range line */}
              <Line
                type="monotone"
                dataKey="value"
                stroke="#3B82F6"
                strokeWidth={2}
                dot={{ fill: '#3B82F6', r: 3 }}
                name="Vibration"
              />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-48 flex items-center justify-center text-gray-500">
            <p>No sensor data yet — simulator chalao</p>
          </div>
        )}
        <div className="mt-2 flex gap-4 text-xs text-gray-400">
          <span>🟢 Normal range: 0.70-0.76 mm/s</span>
          <span>🔴 Anomaly threshold: &gt;0.85 mm/s</span>
        </div>
      </div>

      {/* Two Column Layout */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

        {/* Anomalies List */}
        <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
          <h2 className="text-xl font-semibold mb-4 text-gray-200">
            ⚠️ Recent Anomalies
          </h2>
          <div className="space-y-3">
            {anomalies.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                No anomalies detected yet
              </p>
            ) : (
              anomalies.map(anomaly => (
                <div key={anomaly.id}
                  className="bg-gray-900 rounded-lg p-4 border border-gray-600">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <p className="font-semibold text-white">
                        {anomaly.machine_name}
                      </p>
                      <p className="text-gray-400 text-xs mt-0.5">
                        {anomaly.sensor_type?.toUpperCase()} •{' '}
                        {new Date(anomaly.created_at).toLocaleString()}
                      </p>
                    </div>
                    <span className={`text-xs px-2 py-1 rounded-full font-semibold
                      ${severityBadge[anomaly.severity] || 'bg-gray-700 text-gray-300'}`}>
                      {anomaly.severity?.toUpperCase()}
                    </span>
                  </div>
                  <div className="flex gap-4 text-sm mt-2">
                    <span className="text-red-400">
                      ↑ {anomaly.detected_value?.toFixed(3)}
                    </span>
                    <span className="text-gray-400">
                      Normal: {anomaly.normal_avg?.toFixed(3)}
                    </span>
                    <span className="text-orange-400 font-semibold">
                      +{anomaly.deviation_percent?.toFixed(1)}%
                    </span>
                  </div>
                  {anomaly.ai_reasoning && (
                    <p className="text-gray-400 text-xs mt-2 italic">
                      🤖 {anomaly.ai_reasoning}
                    </p>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Work Orders */}
        <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
          <h2 className="text-xl font-semibold mb-4 text-gray-200">
            🔧 Work Orders
          </h2>
          <div className="space-y-3">
            {workOrders.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                No work orders yet
              </p>
            ) : (
              workOrders.map(wo => (
                <div key={wo.id}
                  className="bg-gray-900 rounded-lg p-4 border border-gray-600">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <p className="font-semibold text-blue-400 text-sm">
                        #{wo.id.toString().padStart(4, '0')}
                      </p>
                      <p className="text-white text-sm mt-0.5">{wo.title}</p>
                    </div>
                    <span className={`text-xs ${
                      urgencyColor[wo.urgency] || 'text-gray-400'
                    }`}>
                      {wo.urgency === 'immediate' ? '🔴 IMMEDIATE' :
                       wo.urgency === 'within_24h' ? '🟠 24H' : '🟡 WEEK'}
                    </span>
                  </div>
                  {wo.repair_steps && (
                    <div className="mt-2">
                      <p className="text-gray-400 text-xs font-semibold mb-1">
                        Repair Steps:
                      </p>
                      {(Array.isArray(wo.repair_steps)
                        ? wo.repair_steps
                        : JSON.parse(wo.repair_steps)
                      ).slice(0, 3).map((step, i) => (
                        <p key={i} className="text-gray-300 text-xs">
                          {i + 1}. {step}
                        </p>
                      ))}
                    </div>
                  )}
                  <div className="flex justify-between items-center mt-3">
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      wo.status === 'pending'
                        ? 'bg-yellow-900 text-yellow-300'
                        : 'bg-green-900 text-green-300'
                    }`}>
                      {wo.status?.toUpperCase()}
                    </span>
                    <span className="text-gray-500 text-xs">
                      ⏱️ {wo.estimated_time}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="mt-8 text-center text-gray-600 text-sm">
        <p>Digital Twin Maintenance Agent • Powered by Groq AI + Supabase</p>
      </div>
    </div>
  )
}