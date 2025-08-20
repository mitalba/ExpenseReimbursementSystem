import React, { useState, useEffect } from 'react';
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js';
import { Pie } from 'react-chartjs-2';
import { expenses } from '../api';

ChartJS.register(ArcElement, Tooltip, Legend);

function Dashboard() {
  const [summary, setSummary] = useState([]);
  const [month, setMonth] = useState(new Date().getMonth() + 1);
  const [year, setYear] = useState(new Date().getFullYear());

  useEffect(() => {
    fetchSummary();
  }, [month, year]);

  const fetchSummary = async () => {
    try {
      const response = await expenses.getSummary({ month, year });
      setSummary(response.data);
    } catch (error) {
      console.error('Error fetching summary:', error);
    }
  };

  const chartData = {
    labels: summary.map(item => item.category),
    datasets: [
      {
        data: summary.map(item => item.total),
        backgroundColor: [
          '#FF6384',
          '#36A2EB',
          '#FFCE56',
          '#4BC0C0',
          '#9966FF',
          '#FF9F40'
        ],
      },
    ],
  };

  const totalAmount = summary.reduce((sum, item) => sum + item.total, 0);

  return (
    <div className="container">
      <h2>Dashboard</h2>
      
      <div style={{marginBottom: '20px', display: 'flex', gap: '10px'}}>
        <select value={month} onChange={(e) => setMonth(parseInt(e.target.value))}>
          {Array.from({length: 12}, (_, i) => (
            <option key={i + 1} value={i + 1}>
              {new Date(0, i).toLocaleString('default', { month: 'long' })}
            </option>
          ))}
        </select>
        <select value={year} onChange={(e) => setYear(parseInt(e.target.value))}>
          {Array.from({length: 5}, (_, i) => (
            <option key={2024 - i} value={2024 - i}>{2024 - i}</option>
          ))}
        </select>
      </div>

      <div className="dashboard-grid">
        <div className="chart-container">
          <h3>Expenses by Category</h3>
          {summary.length > 0 ? (
            <Pie data={chartData} />
          ) : (
            <p>No expenses found for this period</p>
          )}
        </div>
        
        <div className="chart-container">
          <h3>Summary</h3>
          <div>
            <h4>Total: ${totalAmount.toFixed(2)}</h4>
            {summary.map(item => (
              <div key={item.category} style={{marginBottom: '10px'}}>
                <strong>{item.category}:</strong> ${item.total.toFixed(2)}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;