import React, { useEffect, useState } from 'react';
import axios from 'axios';

function Tasks() {
  const [tasks, setTasks] = useState([]);
  const [taskName, setTaskName] = useState('');
  const [editing, setEditing] = useState(null);
  const [editName, setEditName] = useState('');

  // Fetch all tasks
  useEffect(() => {
    axios.get('http://127.0.0.1:5000/tasks')
      .then(res => setTasks(res.data));
  }, []);

  // Add task
  const addTask = () => {
    axios.post('http://127.0.0.1:5000/tasks', { name: taskName })
      .then(res => setTasks([...tasks, res.data]));
    setTaskName('');
  };

  // Edit task
  const updateTask = (id) => {
    axios.put(`http://127.0.0.1:5000/tasks/${id}`, { name: editName })
      .then(res => {
        setTasks(tasks.map(task => task.id === id ? res.data : task));
        setEditing(null);
        setEditName('');
      });
  };

  // Delete task
  const deleteTask = id => {
    axios.delete(`http://127.0.0.1:5000/tasks/${id}`)
      .then(() => setTasks(tasks.filter(task => task.id !== id)));
  };

  return (
    <div>
      <h2>Task List</h2>
      <ul>
        {tasks.map(task =>
          <li key={task.id}>
            {editing === task.id ? (
              <>
                <input value={editName} onChange={e => setEditName(e.target.value)} />
                <button onClick={() => updateTask(task.id)}>Save</button>
                <button onClick={() => setEditing(null)}>Cancel</button>
              </>
            ) : (
              <>
                {task.name}
                <button onClick={() => { setEditing(task.id); setEditName(task.name); }}>Edit</button>
                <button onClick={() => deleteTask(task.id)}>Delete</button>
              </>
            )}
          </li>
        )}
      </ul>
      <input
        placeholder="New Task"
        value={taskName}
        onChange={e => setTaskName(e.target.value)}
      />
      <button onClick={addTask}>Add Task</button>
    </div>
  );
}

export default Tasks;