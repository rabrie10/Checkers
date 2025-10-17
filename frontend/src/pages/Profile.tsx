import React, { useState, useEffect } from "react";
import { jwtDecode } from "jwt-decode";
import { API_URL } from "../config";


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
    const [createdGameId, setCreatedGameId] = useState<string | null>(null);

    useEffect(() => {
        fetch(`${API_URL}/game/profile`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        })
        .then(response => response.json())
        .then(data => {
            setStats({ wins: data.wins, losses: data.losses, draws: data.draws });
            setUsername(data.username);
        });
    }, [token]);

    const handleCreateGame = async () => {
        const response = await fetch(`${API_URL}/game/create_game`, {
            method: "POST",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });
        const data = await response.json();
        setCreatedGameId(data.game_id);
    };

    const handleCopyGameId = () => {
        if (createdGameId) {
            navigator.clipboard.writeText(createdGameId);
            alert("Game ID copied to clipboard!");
        }
    };

    const handleStartMyGame = () => {
        if (createdGameId) {
            onStartGame(createdGameId);
        }
    };

    const handleJoinGame = async () => {
        const gameId = prompt("Enter game ID:");
        if (gameId) {
            onStartGame(gameId);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-indigo-900 to-slate-900">
          <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxnIGZpbGw9IiMzNzM3MzciIGZpbGwtb3BhY2l0eT0iMC4wMyI+PHBhdGggZD0iTTM2IDM0djJoLTJjMC0yIDItMiAyLTJ6Ii8+PC9nPjwvZz48L3N2Zz4=')] opacity-20"></div>
          
          <div className="relative z-10 container mx-auto px-4 py-8">
            {/* Header */}
            <div className="text-center mb-12">
              <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full mb-6 shadow-2xl">
                <span className="text-3xl font-bold text-white">👑</span>
              </div>
              <h1 className="text-4xl font-bold text-white mb-2">Welcome, {username}</h1>
              <p className="text-gray-400 text-lg">Ready for your next challenge?</p>
            </div>

            <div className="max-w-4xl mx-auto grid gap-8 md:grid-cols-2">
              {/* Stats Card */}
              <div className="bg-white/10 backdrop-blur-md rounded-2xl shadow-2xl border border-white/20 p-8">
                <h2 className="text-2xl font-bold text-white mb-6 flex items-center">
                  <span className="mr-3">📊</span>
                  Your Stats
                </h2>
                <div className="grid grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-green-500/20 rounded-lg border border-green-500/30">
                    <div className="text-3xl font-bold text-green-400">{stats.wins}</div>
                    <div className="text-sm text-green-300">Wins</div>
                  </div>
                  <div className="text-center p-4 bg-red-500/20 rounded-lg border border-red-500/30">
                    <div className="text-3xl font-bold text-red-400">{stats.losses}</div>
                    <div className="text-sm text-red-300">Losses</div>
                  </div>
                  <div className="text-center p-4 bg-yellow-500/20 rounded-lg border border-yellow-500/30">
                    <div className="text-3xl font-bold text-yellow-400">{stats.draws}</div>
                    <div className="text-sm text-yellow-300">Draws</div>
                  </div>
                </div>
                <div className="mt-6 text-center">
                  <div className="text-lg text-gray-300">
                    Win Rate: {stats.wins + stats.losses > 0 ? Math.round((stats.wins / (stats.wins + stats.losses)) * 100) : 0}%
                  </div>
                </div>
              </div>

              {/* Game Actions Card */}
              <div className="bg-white/10 backdrop-blur-md rounded-2xl shadow-2xl border border-white/20 p-8">
                <h2 className="text-2xl font-bold text-white mb-6 flex items-center">
                  <span className="mr-3">🎮</span>
                  Game Actions
                </h2>
                
                <div className="space-y-4">
                  <button
                    onClick={handleCreateGame}
                    disabled={!!createdGameId}
                    className="w-full bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600 disabled:from-gray-500 disabled:to-gray-600 text-white font-semibold py-4 px-6 rounded-lg transition-all duration-200 transform hover:scale-105 shadow-lg hover:shadow-xl disabled:cursor-not-allowed disabled:transform-none flex items-center justify-center"
                  >
                    <span className="mr-2">➕</span>
                    Create New Game
                  </button>
                  
                  <button
                    onClick={handleJoinGame}
                    className="w-full bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-semibold py-4 px-6 rounded-lg transition-all duration-200 transform hover:scale-105 shadow-lg hover:shadow-xl flex items-center justify-center"
                  >
                    <span className="mr-2">🔗</span>
                    Join Game
                  </button>
                  
                  <button
                    onClick={onLogout}
                    className="w-full bg-gradient-to-r from-red-500 to-pink-500 hover:from-red-600 hover:to-pink-600 text-white font-semibold py-4 px-6 rounded-lg transition-all duration-200 transform hover:scale-105 shadow-lg hover:shadow-xl flex items-center justify-center"
                  >
                    <span className="mr-2">🚪</span>
                    Logout
                  </button>
                </div>
              </div>
            </div>

            {/* Game ID Display */}
            {createdGameId && (
              <div className="max-w-2xl mx-auto mt-8">
                <div className="bg-gradient-to-r from-blue-500/20 to-purple-500/20 backdrop-blur-md rounded-2xl shadow-2xl border border-blue-500/30 p-8">
                  <div className="text-center mb-6">
                    <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full mb-4 shadow-lg">
                      <span className="text-2xl">🎯</span>
                    </div>
                    <h3 className="text-2xl font-bold text-white mb-2">Game Created Successfully!</h3>
                    <p className="text-gray-300">Share this Game ID with your opponent</p>
                  </div>
                  
                  <div className="bg-white/10 backdrop-blur rounded-lg p-4 mb-6 border border-white/20">
                    <div className="flex items-center justify-between">
                      <code className="text-xl font-mono text-blue-300 flex-1 break-all">{createdGameId}</code>
                      <button
                        onClick={handleCopyGameId}
                        className="ml-4 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white text-sm rounded-lg transition-colors flex items-center"
                      >
                        <span className="mr-1">📋</span>
                        Copy
                      </button>
                    </div>
                  </div>
                  
                  <div className="flex gap-4 justify-center">
                    <button
                      onClick={handleStartMyGame}
                      className="px-6 py-3 bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600 text-white font-semibold rounded-lg transition-all duration-200 transform hover:scale-105 shadow-lg"
                    >
                      🚀 Start Game
                    </button>
                    <button
                      onClick={() => setCreatedGameId(null)}
                      className="px-6 py-3 bg-gray-600 hover:bg-gray-700 text-white font-semibold rounded-lg transition-colors"
                    >
                      ❌ Cancel
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
    );
    }