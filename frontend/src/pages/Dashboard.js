import React, { useState, useEffect } from 'react';
import TaskForm from '../components/TaskForm';
import TaskList from '../components/TaskList';
import CommentForm from '../components/CommentForm';
import CommentList from '../components/CommentList';
import '../styles/Dashboard.css';

const Dashboard = () => {
  const [tasks, setTasks] = useState([]);
  const [selectedTaskId, setSelectedTaskId] = useState(null);
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/tasks');
      if (!response.ok) throw new Error('Failed to fetch tasks');
      const data = await response.json();
      setTasks(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchComments = async (taskId) => {
    try {
      const response = await fetch(`http://localhost:5000/api/tasks/${taskId}/comments`);
      if (!response.ok) throw new Error('Failed to fetch comments');
      const data = await response.json();
      setComments(data);
    } catch (err) {
      console.error('Error fetching comments:', err);
      setComments([]);
    }
  };

  const handleTaskCreated = (newTask) => {
    setTasks([...tasks, newTask]);
  };

  const handleTaskUpdate = (updatedTask) => {
    setTasks(tasks.map((task) => (task.id === updatedTask.id ? updatedTask : task)));
  };

  const handleTaskDelete = (taskId) => {
    setTasks(tasks.filter((task) => task.id !== taskId));
    if (selectedTaskId === taskId) {
      setSelectedTaskId(null);
      setComments([]);
    }
  };

  const handleTaskSelect = (taskId) => {
    setSelectedTaskId(taskId);
    fetchComments(taskId);
  };

  const handleCommentCreated = (newComment) => {
    setComments([...comments, newComment]);
  };

  const handleCommentUpdate = (updatedComment) => {
    setComments(comments.map((comment) => (comment.id === updatedComment.id ? updatedComment : comment)));
  };

  const handleCommentDelete = (commentId) => {
    setComments(comments.filter((comment) => comment.id !== commentId));
  };

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Task Manager</h1>
        <p>Manage your tasks and comments efficiently</p>
      </header>

      {error && <div className="error-alert">{error}</div>}

      <div className="dashboard-content">
        <div className="left-panel">
          <TaskForm onTaskCreated={handleTaskCreated} />
          <TaskList tasks={tasks} onTaskUpdate={handleTaskUpdate} onTaskDelete={handleTaskDelete} />
        </div>

        {selectedTaskId && (
          <div className="right-panel">
            <div className="comments-panel">
              <h2>Comments for Task #{selectedTaskId}</h2>
              <CommentForm taskId={selectedTaskId} onCommentCreated={handleCommentCreated} />
              <CommentList
                comments={comments}
                taskId={selectedTaskId}
                onCommentUpdate={handleCommentUpdate}
                onCommentDelete={handleCommentDelete}
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
