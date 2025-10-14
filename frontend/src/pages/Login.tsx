import React, { useState } from 'react';


interface LoginProps {
    onLogin: (token: string) => void;
    onSwitch: () => void;
}

export default function Login({ onLogin, onSwitch }: LoginProps) {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();

        const response = await fetch('http://localhost:8000/auth/Login', {
            method: 'POST',
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ username, password }),
        });
        if (response.ok) {
            const data = await response.json();
            localStorage.setItem('token', data.access_token);
            onLogin(data.access_token);
        } else {
            alert('Login failed');
        }
    };
    
  return (
    <form onSubmit={handleLogin} className="flex flex-col gap-4">
      <input
        className="p-2 rounded text-black"
        type="text"
        placeholder="Username"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
      />
      <input
        className="p-2 rounded text-black"
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
      />
      <button type="submit" className="bg-emerald-500 px-4 py-2 rounded text-white">
        Login
      </button>
      <p>Don't have an account? 
        <button type="button" onClick={onSwitch} className="text-blue-500 underline">
            Signup
            </button>
      </p>
    </form>
  );
}