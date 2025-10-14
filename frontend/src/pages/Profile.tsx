import React, { useState, useEffect } from "react";
import { jwtDecode } from "jwt-decode";


interface TokenPayload {
    sub: string;
    username?: string;
    exp?: number;
}

interface ProfileProps {
    token: string;
    onLogout: () => void;
    onStartGame: (id: string) => void;
}

export default function Profile({ token, onLogout, onStartGame }: ProfileProps) {
    const [username, setUsername] = useState<string | null>(null);
    const [stats, setStats] = useState<{ wins: number; losses: number; draws: number }>({ wins: 0, losses: 0, draws: 0 });

    useEffect(() => {
        if (token) {
            const decoded = jwtDecode<TokenPayload>(token);
            setUsername(decoded.sub ?? null);
        }

        fetch("http://localhost:8000/game/profile", {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        })
        .then(response => response.json())
        .then(data => setStats(data));
    }, [token]);

    const handleCreateGame = async () => {
        const response = await fetch("http://localhost:8000/game/create_game", {
            method: "POST",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });
        const data = await response.json();
        alert(`Game created: ${data.game_id}`);
        if (data.game_id) onStartGame(data.game_id);
    };

    const handleJoinGame = async () => {
        const gameId = prompt("Enter game ID:");
        if (gameId) {
            onStartGame(gameId);
        }
    };

    return (
        <div className="flex flex-col items-center mt-10 space-y-6">
          <h1 className="text-2xl font-bold">Welcome, {username}</h1>
    
          <div className="bg-gray-100 p-4 rounded shadow-md w-64 text-center">
            <p>Wins: {stats.wins}</p>
            <p>Losses: {stats.losses}</p>
            <p>Draws: {stats.draws}</p>
          </div>
    
          <div className="flex gap-3">
            <button
              onClick={handleCreateGame}
              className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
            >
              Create Game
            </button>
            <button
              onClick={handleJoinGame}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Join Game
            </button>
            <button
              onClick={onLogout}
              className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </div>
      );
    }