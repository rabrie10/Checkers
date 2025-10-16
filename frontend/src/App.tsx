import React, { useState } from "react";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Profile from "./pages/Profile";
import Board from "./components/Board";


type View = "login" | "signup" | "profile" | "board";

function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [view, setView] = useState<View>(token ? "profile" : "login");
  const [gameId, setGameId] = useState<string | null>(null);

  const handleLogin = (t: string) => {
    localStorage.setItem("token", t);
    setToken(t);
    setView("profile");
  };

  const handleSignup = (t: string) => {
    localStorage.setItem("token", t);
    setToken(t);
    setView("profile");
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    setToken(null);
    setView("login");
  };

  const handleStartGame = (id: string) => {
    setGameId(id);
    setView("board");
  };

  const handleBackToProfile = () => {
    setGameId(null);
    setView("profile");
  };

  if (view === "login") {
    return <Login 
    onLogin={handleLogin}
    onSwitch={() => setView("signup")}
    />;
  }

  if (view === "signup") {
    return <Signup 
    onSignup={handleSignup}
    onSwitch={() => setView("login")}
    />;
  }

  if (view === "profile") {
    return (
      <Profile
        token={token!}
        onLogout={handleLogout}
        onStartGame={handleStartGame}
      />
    );
  }

  if (view === "board" && gameId) {
    return <Board 
    gameId={gameId} 
    token={token!} 
    onLogout= { () => {
        localStorage.removeItem("token");
        setToken(null);
        setView("login");
      }}
    onBackToProfile={handleBackToProfile}
    />;
  }

  return <div>Loading...</div>;
}

export default App;
