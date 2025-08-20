import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { expenses } from '../api';

function AddExpense() {
  const [formData, setFormData] = useState({
    amount: '',
    category: '',
    date: '',
    description: '',
    bill_image: null
  });
  const navigate = useNavigate();

  const categories = ['Food', 'Transport', 'Office Supplies', 'Travel', 'Other'];

  const handleChange = (e) => {
    if (e.target.name === 'bill_image') {
      setFormData({
        ...formData,
        [e.target.name]: e.target.files[0]
      });
    } else {
      setFormData({
        ...formData,
        [e.target.name]: e.target.value
      });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    console.log('Form data:', formData);
    
    const data = new FormData();
    data.append('amount', formData.amount);
    data.append('category', formData.category);
    data.append('date', formData.date);
    data.append('description', formData.description || '');
    if (formData.bill_image) {
      data.append('bill_image', formData.bill_image);
    }

    // Log FormData contents
    for (let [key, value] of data.entries()) {
      console.log(key, value);
    }

    try {
      const response = await expenses.create(data);
      console.log('Success:', response);
      navigate('/expenses');
    } catch (error) {
      console.error('Error creating expense:', error);
      console.error('Error response:', error.response?.data);
      alert('Error creating expense: ' + (error.response?.data?.detail || error.message));
    }
  };

  return (
    <div className="container">
      <div className="form">
        <h2>Add Expense</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Amount:</label>
            <input
              type="number"
              step="0.01"
              name="amount"
              value={formData.amount}
              onChange={handleChange}
              required
            />
          </div>
          <div className="form-group">
            <label>Category:</label>
            <select
              name="category"
              value={formData.category}
              onChange={handleChange}
              required
            >
              <option value="">Select Category</option>
              {categories.map(cat => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>Date:</label>
            <input
              type="date"
              name="date"
              value={formData.date}
              onChange={handleChange}
              required
            />
          </div>
          <div className="form-group">
            <label>Description:</label>
            <textarea
              name="description"
              value={formData.description}
              onChange={handleChange}
              rows="3"
            />
          </div>
          <div className="form-group">
            <label>Bill Image:</label>
            <input
              type="file"
              name="bill_image"
              onChange={handleChange}
              accept="image/*"
            />
          </div>
          <button type="submit" className="btn">Add Expense</button>
        </form>
      </div>
    </div>
  );
}

export default AddExpense;