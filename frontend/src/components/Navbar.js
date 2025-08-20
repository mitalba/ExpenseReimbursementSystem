import React from 'react';
import { Link } from 'react-router-dom';

function Navbar({ onLogout }) {
  return (
    <nav className="navbar">
      <div className="container">
        <div>
          <Link to="/dashboard">Dashboard</Link>
          <Link to="/add-expense">Add Expense</Link>
          <Link to="/expenses">Expenses</Link>
          <Link to="/users">User Management</Link>
        </div>
        <button className="btn" onClick={onLogout}>Logout</button>
      </div>
    </nav>
  );
}

export default Navbar;