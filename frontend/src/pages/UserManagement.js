import React, { useState, useEffect } from 'react';
import { expenses } from '../api';

function UserManagement() {
  const [users, setUsers] = useState([]);
  const [roles, setRoles] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [editData, setEditData] = useState({});
  const [error, setError] = useState('');

  useEffect(() => {
    fetchUsers();
    fetchRoles();
  }, []);

  const fetchUsers = async () => {
    try {
      const response = await expenses.getUsers();
      setUsers(response.data);
      setError('');
    } catch (error) {
      console.error('Error fetching users:', error);
      if (error.response?.status === 403) {
        setError('Access denied. Admin privileges required.');
      } else {
        setError('Error loading users.');
      }
    }
  };

  const fetchRoles = async () => {
    try {
      const response = await expenses.getRoles();
      setRoles(response.data);
    } catch (error) {
      console.error('Error fetching roles:', error);
    }
  };

  const handleEdit = (user) => {
    setEditingId(user.id);
    setEditData({
      name: user.name,
      email: user.email,
      role_id: user.role_id || ''
    });
  };

  const handleUpdate = async (id) => {
    try {
      await expenses.updateUser(id, editData);
      setEditingId(null);
      fetchUsers();
    } catch (error) {
      console.error('Error updating user:', error);
      alert('Error updating user');
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this user?')) {
      try {
        await expenses.deleteUser(id);
        fetchUsers();
      } catch (error) {
        console.error('Error deleting user:', error);
        alert('Error deleting user');
      }
    }
  };

  const getRoleName = (roleId) => {
    const role = roles.find(r => r.id === roleId);
    return role ? role.name : 'No Role';
  };

  return (
    <div className="container">
      <h2>User Management</h2>
      
      {error && (
        <div style={{color: 'red', marginBottom: '20px', padding: '10px', backgroundColor: '#ffe6e6', border: '1px solid #ff0000', borderRadius: '4px'}}>
          {error}
        </div>
      )}
      
      <div className="expense-list">
        {users.map(user => (
          <div key={user.id} className="expense-item">
            {editingId === user.id ? (
              <div style={{display: 'flex', gap: '10px', alignItems: 'center', width: '100%'}}>
                <input
                  type="text"
                  value={editData.name}
                  onChange={(e) => setEditData({...editData, name: e.target.value})}
                  placeholder="Name"
                />
                <input
                  type="email"
                  value={editData.email}
                  onChange={(e) => setEditData({...editData, email: e.target.value})}
                  placeholder="Email"
                />
                <select
                  value={editData.role_id}
                  onChange={(e) => setEditData({...editData, role_id: parseInt(e.target.value)})}
                >
                  <option value="">Select Role</option>
                  {roles.map(role => (
                    <option key={role.id} value={role.id}>{role.name}</option>
                  ))}
                </select>
                <button className="btn" onClick={() => handleUpdate(user.id)}>Save</button>
                <button className="btn" onClick={() => setEditingId(null)}>Cancel</button>
              </div>
            ) : (
              <>
                <div>
                  <strong>{user.name}</strong> - {user.email}
                  <br />
                  <small>Role: {getRoleName(user.role_id)}</small>
                </div>
                <div>
                  <button className="btn" onClick={() => handleEdit(user)}>Edit</button>
                  <button className="btn btn-danger" onClick={() => handleDelete(user.id)}>Delete</button>
                </div>
              </>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default UserManagement;