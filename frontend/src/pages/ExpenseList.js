import React, { useState, useEffect } from 'react';
import { expenses } from '../api';

function ExpenseList() {
  const [expenseList, setExpenseList] = useState([]);
  const [filters, setFilters] = useState({
    category: '',
    start_date: '',
    end_date: ''
  });
  const [editingId, setEditingId] = useState(null);
  const [editData, setEditData] = useState({});

  const categories = ['Food', 'Transport', 'Office Supplies', 'Travel', 'Other'];

  useEffect(() => {
    fetchExpenses();
  }, [filters]);

  const fetchExpenses = async () => {
    try {
      const response = await expenses.getAll(filters);
      setExpenseList(response.data);
    } catch (error) {
      console.error('Error fetching expenses:', error);
    }
  };

  const handleFilterChange = (e) => {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value
    });
  };

  const handleEdit = (expense) => {
    setEditingId(expense.id);
    setEditData({
      amount: expense.amount,
      category: expense.category,
      date: expense.date.split('T')[0],
      description: expense.description || ''
    });
  };

  const handleUpdate = async (id) => {
    try {
      await expenses.update(id, editData);
      setEditingId(null);
      fetchExpenses();
    } catch (error) {
      console.error('Error updating expense:', error);
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this expense?')) {
      try {
        await expenses.delete(id);
        fetchExpenses();
      } catch (error) {
        console.error('Error deleting expense:', error);
      }
    }
  };

  return (
    <div className="container">
      <h2>Expenses</h2>
      
      <div style={{marginBottom: '20px', display: 'flex', gap: '10px'}}>
        <select name="category" value={filters.category} onChange={handleFilterChange}>
          <option value="">All Categories</option>
          {categories.map(cat => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>
        <input
          type="date"
          name="start_date"
          value={filters.start_date}
          onChange={handleFilterChange}
          placeholder="Start Date"
        />
        <input
          type="date"
          name="end_date"
          value={filters.end_date}
          onChange={handleFilterChange}
          placeholder="End Date"
        />
      </div>

      <div className="expense-list">
        {expenseList.map(expense => (
          <div key={expense.id} className="expense-item">
            {editingId === expense.id ? (
              <div style={{display: 'flex', gap: '10px', alignItems: 'center', width: '100%'}}>
                <input
                  type="number"
                  step="0.01"
                  value={editData.amount}
                  onChange={(e) => setEditData({...editData, amount: e.target.value})}
                />
                <select
                  value={editData.category}
                  onChange={(e) => setEditData({...editData, category: e.target.value})}
                >
                  {categories.map(cat => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
                <input
                  type="date"
                  value={editData.date}
                  onChange={(e) => setEditData({...editData, date: e.target.value})}
                />
                <input
                  type="text"
                  value={editData.description}
                  onChange={(e) => setEditData({...editData, description: e.target.value})}
                  placeholder="Description"
                />
                <button className="btn" onClick={() => handleUpdate(expense.id)}>Save</button>
                <button className="btn" onClick={() => setEditingId(null)}>Cancel</button>
              </div>
            ) : (
              <>
                <div>
                  <strong>${expense.amount}</strong> - {expense.category}
                  <br />
                  <small>{new Date(expense.date).toLocaleDateString()}</small>
                  {expense.description && <p>{expense.description}</p>}
                  {expense.bill_image && (
                    <div style={{marginTop: '10px'}}>
                      <img 
                        src={`http://localhost:8000/${expense.bill_image}`} 
                        alt="Bill" 
                        style={{maxWidth: '200px', maxHeight: '150px', borderRadius: '4px'}}
                      />
                    </div>
                  )}
                </div>
                <div>
                  <button className="btn" onClick={() => handleEdit(expense)}>Edit</button>
                  <button className="btn btn-danger" onClick={() => handleDelete(expense.id)}>Delete</button>
                </div>
              </>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default ExpenseList;