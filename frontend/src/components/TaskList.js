import React, { useState, useEffect } from 'react';
import '../styles/TaskList.css';

const TaskList = ({ tasks, onTaskUpdate, onTaskDelete }) => {
  const [expandedTaskId, setExpandedTaskId] = useState(null);
  const [editingTaskId, setEditingTaskId] = useState(null);
  const [editFormData, setEditFormData] = useState({});

  const handleEdit = (task) => {
    setEditingTaskId(task.id);
    setEditFormData({ ...task });
  };

  const handleSave = async (taskId) => {
    try {
      const response = await fetch(`http://localhost:5000/api/tasks/${taskId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(editFormData),
      });

      if (!response.ok) {
        throw new Error('Failed to update task');
      }

      const updatedTask = await response.json();
      onTaskUpdate(updatedTask);
      setEditingTaskId(null);
    } catch (error) {
      console.error('Error updating task:', error);
    }
  };

  const handleDelete = async (taskId) => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      try {
        const response = await fetch(`http://localhost:5000/api/tasks/${taskId}`, {
          method: 'DELETE',
        });

        if (!response.ok) {
          throw new Error('Failed to delete task');
        }

        onTaskDelete(taskId);
      } catch (error) {
        console.error('Error deleting task:', error);
      }
    }
  };

  const handleCancel = () => {
    setEditingTaskId(null);
    setEditFormData({});
  };

  if (!tasks || tasks.length === 0) {
    return <div className="task-list empty">No tasks yet. Create one to get started!</div>;
  }

  return (
    <div className="task-list">
      {tasks.map((task) => (
        <div key={task.id} className="task-item">
          {editingTaskId === task.id ? (
            <div className="task-edit-form">
              <input
                type="text"
                value={editFormData.title || ''}
                onChange={(e) => setEditFormData({ ...editFormData, title: e.target.value })}
                placeholder="Title"
              />
              <textarea
                value={editFormData.description || ''}
                onChange={(e) => setEditFormData({ ...editFormData, description: e.target.value })}
                placeholder="Description"
                rows="3"
              />
              <select
                value={editFormData.status || 'pending'}
                onChange={(e) => setEditFormData({ ...editFormData, status: e.target.value })}
              >
                <option value="pending">Pending</option>
                <option value="in_progress">In Progress</option>
                <option value="completed">Completed</option>
              </select>
              <div className="form-actions">
                <button onClick={() => handleSave(task.id)} className="btn-save">Save</button>
                <button onClick={handleCancel} className="btn-cancel">Cancel</button>
              </div>
            </div>
          ) : (
            <>
              <div className="task-header" onClick={() => setExpandedTaskId(expandedTaskId === task.id ? null : task.id)}>
                <div className="task-title">
                  <h3>{task.title}</h3>
                  <span className={`status status-${task.status}`}>{task.status}</span>
                </div>
                <span className="expand-icon">{expandedTaskId === task.id ? '▼' : '▶'}</span>
              </div>

              {expandedTaskId === task.id && (
                <div className="task-details">
                  <p className="description">{task.description}</p>
                  <p className="meta">Comments: {task.comments_count}</p>
                  <p className="meta">Created: {new Date(task.created_at).toLocaleDateString()}</p>
                  <div className="task-actions">
                    <button onClick={() => handleEdit(task)} className="btn-edit">Edit</button>
                    <button onClick={() => handleDelete(task.id)} className="btn-delete">Delete</button>
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      ))}
    </div>
  );
};

export default TaskList;
