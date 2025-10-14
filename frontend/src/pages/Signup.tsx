import React, { useState } from "react";

interface SignupProps {
  onSignup: (token: string) => void;
  onSwitch: () => void;
}

export default function Signup({ onSignup, onSwitch }: SignupProps) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const handleSignup = async (e: React.FormEvent) => {
    e.preventDefault();

    const response = await fetch("http://localhost:8000/auth/Signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });

    if (response.ok) {
      const data = await response.json();
      localStorage.setItem("token", data.access_token);
      onSignup(data.access_token);
    } else {
      alert("Signup failed");
    }
  };

  return (
    <form onSubmit={handleSignup} className="flex flex-col gap-4">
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
        Signup
      </button>
      <p>
        Already have an account?{" "}
        <button
          type="button"
          onClick={onSwitch}
          className="text-blue-500 underline"
        >
          Login
        </button>
      </p>
    </form>
  );
}
