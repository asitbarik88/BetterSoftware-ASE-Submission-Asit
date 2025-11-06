import React, { useState } from 'react';
import '../styles/CommentList.css';

const CommentList = ({ comments, taskId, onCommentUpdate, onCommentDelete }) => {
  const [editingCommentId, setEditingCommentId] = useState(null);
  const [editFormData, setEditFormData] = useState({});

  const handleEdit = (comment) => {
    setEditingCommentId(comment.id);
    setEditFormData({ ...comment });
  };

  const handleSave = async (commentId) => {
    try {
      const response = await fetch(`http://localhost:5000/api/tasks/${taskId}/comments/${commentId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(editFormData),
      });

      if (!response.ok) {
        throw new Error('Failed to update comment');
      }

      const updatedComment = await response.json();
      onCommentUpdate(updatedComment);
      setEditingCommentId(null);
    } catch (error) {
      console.error('Error updating comment:', error);
    }
  };

  const handleDelete = async (commentId) => {
    if (window.confirm('Are you sure you want to delete this comment?')) {
      try {
        const response = await fetch(`http://localhost:5000/api/tasks/${taskId}/comments/${commentId}`, {
          method: 'DELETE',
        });

        if (!response.ok) {
          throw new Error('Failed to delete comment');
        }

        onCommentDelete(commentId);
      } catch (error) {
        console.error('Error deleting comment:', error);
      }
    }
  };

  const handleCancel = () => {
    setEditingCommentId(null);
    setEditFormData({});
  };

  if (!comments || comments.length === 0) {
    return <div className="comments-section empty">No comments yet.</div>;
  }

  return (
    <div className="comments-list">
      {comments.map((comment) => (
        <div key={comment.id} className="comment-item">
          {editingCommentId === comment.id ? (
            <div className="comment-edit-form">
              <input
                type="text"
                value={editFormData.author || ''}
                onChange={(e) => setEditFormData({ ...editFormData, author: e.target.value })}
                placeholder="Author"
              />
              <textarea
                value={editFormData.content || ''}
                onChange={(e) => setEditFormData({ ...editFormData, content: e.target.value })}
                placeholder="Comment"
                rows="3"
              />
              <div className="form-actions">
                <button onClick={() => handleSave(comment.id)} className="btn-save">Save</button>
                <button onClick={handleCancel} className="btn-cancel">Cancel</button>
              </div>
            </div>
          ) : (
            <>
              <div className="comment-header">
                <strong>{comment.author}</strong>
                <span className="timestamp">{new Date(comment.created_at).toLocaleDateString()}</span>
              </div>
              <p className="comment-content">{comment.content}</p>
              <div className="comment-actions">
                <button onClick={() => handleEdit(comment)} className="btn-edit">Edit</button>
                <button onClick={() => handleDelete(comment.id)} className="btn-delete">Delete</button>
              </div>
            </>
          )}
        </div>
      ))}
    </div>
  );
};

export default CommentList;
