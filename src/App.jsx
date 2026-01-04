import React, { useState, useMemo } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';
import { Calculator, TrendingUp, Activity } from 'lucide-react';

// Black-Scholes Implementation
const normalCDF = (x) => {
  const t = 1 / (1 + 0.2316419 * Math.abs(x));
  const d = 0.3989423 * Math.exp(-x * x / 2);
  const prob = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
  return x > 0 ? 1 - prob : prob;
};

const normalPDF = (x) => {
  return Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI);
};

const blackScholes = (spot, strike, time, rate, vol, dividend, isCall) => {
  const d1 = (Math.log(spot / strike) + (rate - dividend + 0.5 * vol * vol) * time) / (vol * Math.sqrt(time));
  const d2 = d1 - vol * Math.sqrt(time);
  
  let price, delta, gamma, vega, theta, rho;
  
  if (isCall) {
    price = spot * Math.exp(-dividend * time) * normalCDF(d1) - strike * Math.exp(-rate * time) * normalCDF(d2);
    delta = Math.exp(-dividend * time) * normalCDF(d1);
    rho = strike * time * Math.exp(-rate * time) * normalCDF(d2) / 100;
  } else {
    price = strike * Math.exp(-rate * time) * normalCDF(-d2) - spot * Math.exp(-dividend * time) * normalCDF(-d1);
    delta = -Math.exp(-dividend * time) * normalCDF(-d1);
    rho = -strike * time * Math.exp(-rate * time) * normalCDF(-d2) / 100;
  }
  
  gamma = Math.exp(-dividend * time) * normalPDF(d1) / (spot * vol * Math.sqrt(time));
  vega = spot * Math.exp(-dividend * time) * normalPDF(d1) * Math.sqrt(time) / 100;
  theta = (-spot * normalPDF(d1) * vol * Math.exp(-dividend * time) / (2 * Math.sqrt(time)) 
          - (isCall ? 1 : -1) * rate * strike * Math.exp(-rate * time) * normalCDF(isCall ? d2 : -d2)
          + (isCall ? 1 : -1) * dividend * spot * Math.exp(-dividend * time) * normalCDF(isCall ? d1 : -d1)) / 365;
  
  return { price, delta, gamma, vega, theta, rho };
};

const strategies = {
  'Long Call': [{ type: 'call', position: 1 }],
  'Long Put': [{ type: 'put', position: 1 }],
  'Covered Call': [{ type: 'stock', position: 1 }, { type: 'call', position: -1, strikeOffset: 5 }],
  'Protective Put': [{ type: 'stock', position: 1 }, { type: 'put', position: 1, strikeOffset: -5 }],
  'Long Straddle': [{ type: 'call', position: 1 }, { type: 'put', position: 1 }],
  'Short Straddle': [{ type: 'call', position: -1 }, { type: 'put', position: -1 }],
  'Long Strangle': [{ type: 'call', position: 1, strikeOffset: 5 }, { type: 'put', position: 1, strikeOffset: -5 }],
  'Short Strangle': [{ type: 'call', position: -1, strikeOffset: 5 }, { type: 'put', position: -1, strikeOffset: -5 }],
  'Bull Call Spread': [{ type: 'call', position: 1 }, { type: 'call', position: -1, strikeOffset: 5 }],
  'Bear Put Spread': [{ type: 'put', position: 1 }, { type: 'put', position: -1, strikeOffset: -5 }],
  'Long Butterfly': [
    { type: 'call', position: 1, strikeOffset: -5 },
    { type: 'call', position: -2 },
    { type: 'call', position: 1, strikeOffset: 5 }
  ],
  'Iron Condor': [
    { type: 'put', position: 1, strikeOffset: -10 },
    { type: 'put', position: -1, strikeOffset: -5 },
    { type: 'call', position: -1, strikeOffset: 5 },
    { type: 'call', position: 1, strikeOffset: 10 }
  ]
};

const OptionsAnalyzer = () => {
  const [spot, setSpot] = useState(100);
  const [vol, setVol] = useState(0.25);
  const [dte, setDte] = useState(45);
  const [rate, setRate] = useState(0.05);
  const [dividend, setDividend] = useState(0);
  const [strategy, setStrategy] = useState('Long Call');
  const [strike, setStrike] = useState(100);

  const results = useMemo(() => {
    const time = dte / 365;
    const strategyLegs = strategies[strategy];
    
    let totalPremium = 0;
    let netDelta = 0, netGamma = 0, netVega = 0, netTheta = 0, netRho = 0;
    const legs = [];

    strategyLegs.forEach(leg => {
      if (leg.type === 'stock') {
        const stockValue = spot * leg.position;
        totalPremium -= stockValue;
        netDelta += leg.position;
        legs.push({
          type: 'Stock',
          strike: spot,
          position: leg.position,
          premium: stockValue,
          delta: leg.position
        });
      } else {
        const legStrike = strike + (leg.strikeOffset || 0);
        const isCall = leg.type === 'call';
        const greeks = blackScholes(spot, legStrike, time, rate, vol, dividend, isCall);
        
        const premium = greeks.price * leg.position;
        totalPremium -= premium;
        
        netDelta += greeks.delta * leg.position;
        netGamma += greeks.gamma * leg.position;
        netVega += greeks.vega * leg.position;
        netTheta += greeks.theta * leg.position;
        netRho += greeks.rho * leg.position;
        
        legs.push({
          type: isCall ? 'Call' : 'Put',
          strike: legStrike,
          position: leg.position,
          premium: greeks.price,
          delta: greeks.delta,
          gamma: greeks.gamma,
          vega: greeks.vega,
          theta: greeks.theta
        });
      }
    });

    // Generate P&L curve
    const spotRange = [];
    const plData = [];
    const minSpot = spot * 0.7;
    const maxSpot = spot * 1.3;
    
    for (let s = minSpot; s <= maxSpot; s += (maxSpot - minSpot) / 100) {
      let pl = totalPremium;
      
      strategyLegs.forEach(leg => {
        if (leg.type === 'stock') {
          pl += (s - spot) * leg.position;
        } else {
          const legStrike = strike + (leg.strikeOffset || 0);
          const intrinsic = leg.type === 'call' 
            ? Math.max(0, s - legStrike) 
            : Math.max(0, legStrike - s);
          pl += intrinsic * leg.position;
        }
      });
      
      plData.push({ spot: s.toFixed(2), pl: pl.toFixed(2) });
    }

    // Calculate breakeven points
    const breakevens = [];
    for (let i = 1; i < plData.length; i++) {
      if ((plData[i-1].pl < 0 && plData[i].pl >= 0) || (plData[i-1].pl >= 0 && plData[i].pl < 0)) {
        breakevens.push(parseFloat(plData[i].spot));
      }
    }

    // Max profit/loss
    const pls = plData.map(d => parseFloat(d.pl));
    const maxProfit = Math.max(...pls);
    const maxLoss = Math.min(...pls);

    return {
      totalPremium,
      netDelta,
      netGamma,
      netVega,
      netTheta,
      netRho,
      legs,
      plData,
      breakevens,
      maxProfit,
      maxLoss
    };
  }, [spot, vol, dte, rate, dividend, strategy, strike]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 text-white p-6">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-2">
            <Calculator className="w-8 h-8 text-blue-400" />
            <h1 className="text-3xl font-bold">Options Strategy Analyzer</h1>
          </div>
          <p className="text-slate-400">Professional options pricing and strategy analysis with Greeks</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
          {/* Controls */}
          <div className="lg:col-span-1 bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
              <Activity className="w-5 h-5 text-blue-400" />
              Market Parameters
            </h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Strategy</label>
                <select 
                  value={strategy} 
                  onChange={(e) => setStrategy(e.target.value)}
                  className="w-full bg-slate-700 border border-slate-600 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {Object.keys(strategies).map(s => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Spot Price: ${spot}
                </label>
                <input 
                  type="range" 
                  min="50" 
                  max="200" 
                  value={spot}
                  onChange={(e) => setSpot(Number(e.target.value))}
                  className="w-full"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Strike Price: ${strike}
                </label>
                <input 
                  type="range" 
                  min="50" 
                  max="200" 
                  value={strike}
                  onChange={(e) => setStrike(Number(e.target.value))}
                  className="w-full"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Volatility: {(vol * 100).toFixed(0)}%
                </label>
                <input 
                  type="range" 
                  min="5" 
                  max="100" 
                  value={vol * 100}
                  onChange={(e) => setVol(Number(e.target.value) / 100)}
                  className="w-full"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Days to Expiry: {dte}
                </label>
                <input 
                  type="range" 
                  min="1" 
                  max="365" 
                  value={dte}
                  onChange={(e) => setDte(Number(e.target.value))}
                  className="w-full"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Risk-Free Rate: {(rate * 100).toFixed(1)}%
                </label>
                <input 
                  type="range" 
                  min="0" 
                  max="10" 
                  step="0.1"
                  value={rate * 100}
                  onChange={(e) => setRate(Number(e.target.value) / 100)}
                  className="w-full"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Dividend Yield: {(dividend * 100).toFixed(1)}%
                </label>
                <input 
                  type="range" 
                  min="0" 
                  max="5" 
                  step="0.1"
                  value={dividend * 100}
                  onChange={(e) => setDividend(Number(e.target.value) / 100)}
                  className="w-full"
                />
              </div>
            </div>
          </div>

          {/* Chart and Metrics */}
          <div className="lg:col-span-2 space-y-6">
            {/* P&L Chart */}
            <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-6">
              <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-green-400" />
                Profit & Loss at Expiration
              </h2>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={results.plData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                  <XAxis 
                    dataKey="spot" 
                    stroke="#94a3b8"
                    label={{ value: 'Spot Price', position: 'insideBottom', offset: -5, fill: '#94a3b8' }}
                  />
                  <YAxis 
                    stroke="#94a3b8"
                    label={{ value: 'P&L ($)', angle: -90, position: 'insideLeft', fill: '#94a3b8' }}
                  />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }}
                    labelStyle={{ color: '#94a3b8' }}
                  />
                  <ReferenceLine y={0} stroke="#64748b" strokeDasharray="3 3" />
                  <ReferenceLine x={spot} stroke="#3b82f6" strokeDasharray="3 3" label={{ value: 'Current', fill: '#3b82f6' }} />
                  <Line type="monotone" dataKey="pl" stroke="#10b981" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>

            {/* Key Metrics */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-4">
                <div className="text-sm text-slate-400 mb-1">Net Premium</div>
                <div className={`text-2xl font-bold ${results.totalPremium >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                  ${results.totalPremium.toFixed(2)}
                </div>
              </div>
              <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-4">
                <div className="text-sm text-slate-400 mb-1">Max Profit</div>
                <div className="text-2xl font-bold text-green-400">
                  ${results.maxProfit === Infinity ? '∞' : results.maxProfit.toFixed(2)}
                </div>
              </div>
              <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-4">
                <div className="text-sm text-slate-400 mb-1">Max Loss</div>
                <div className="text-2xl font-bold text-red-400">
                  ${results.maxLoss === -Infinity ? '∞' : results.maxLoss.toFixed(2)}
                </div>
              </div>
              <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-4">
                <div className="text-sm text-slate-400 mb-1">Breakevens</div>
                <div className="text-lg font-bold text-blue-400">
                  {results.breakevens.length > 0 ? results.breakevens.map(b => `$${b.toFixed(2)}`).join(', ') : 'None'}
                </div>
              </div>
            </div>

            {/* Greeks */}
            <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-6">
              <h2 className="text-xl font-semibold mb-4">Portfolio Greeks</h2>
              <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                <div>
                  <div className="text-sm text-slate-400 mb-1">Delta (Δ)</div>
                  <div className="text-xl font-semibold">{results.netDelta.toFixed(3)}</div>
                </div>
                <div>
                  <div className="text-sm text-slate-400 mb-1">Gamma (Γ)</div>
                  <div className="text-xl font-semibold">{results.netGamma.toFixed(4)}</div>
                </div>
                <div>
                  <div className="text-sm text-slate-400 mb-1">Vega (ν)</div>
                  <div className="text-xl font-semibold">{results.netVega.toFixed(2)}</div>
                </div>
                <div>
                  <div className="text-sm text-slate-400 mb-1">Theta (Θ)</div>
                  <div className="text-xl font-semibold">{results.netTheta.toFixed(2)}</div>
                </div>
                <div>
                  <div className="text-sm text-slate-400 mb-1">Rho (ρ)</div>
                  <div className="text-xl font-semibold">{results.netRho.toFixed(2)}</div>
                </div>
              </div>
            </div>

            {/* Strategy Legs */}
            <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-6">
              <h2 className="text-xl font-semibold mb-4">Strategy Legs</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="border-b border-slate-700">
                    <tr className="text-left">
                      <th className="pb-2">Type</th>
                      <th className="pb-2">Strike</th>
                      <th className="pb-2">Position</th>
                      <th className="pb-2">Premium</th>
                      <th className="pb-2">Delta</th>
                      <th className="pb-2">Gamma</th>
                      <th className="pb-2">Theta</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-700">
                    {results.legs.map((leg, i) => (
                      <tr key={i}>
                        <td className="py-2">{leg.type}</td>
                        <td>${leg.strike.toFixed(2)}</td>
                        <td className={leg.position > 0 ? 'text-green-400' : 'text-red-400'}>
                          {leg.position > 0 ? 'Long' : 'Short'} {Math.abs(leg.position)}
                        </td>
                        <td>${leg.premium.toFixed(2)}</td>
                        <td>{leg.delta?.toFixed(3) || '-'}</td>
                        <td>{leg.gamma?.toFixed(4) || '-'}</td>
                        <td>{leg.theta?.toFixed(2) || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OptionsAnalyzer;