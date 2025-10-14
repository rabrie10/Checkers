import React, { useEffect, useRef, useState } from "react";
import { jwtDecode } from "jwt-decode";

export type Piece = {
  player: "Player1" | "Player2";
  king: boolean;
};

export type Square = {
  idx: number;
  color: "Black" | "White";
  piece: Piece | null;
};

interface BoardProps {
  gameId: string;
  token: string;
  onLogout: () => void;
}

interface TokenPayload {
  sub: string;
  exp?: number;
  iat?: number;
}

export default function Board({ gameId, token, onLogout }: BoardProps) {
  // ✅ Safely decode the token
  let playerId: string | null = null;
  try {
    if (token && typeof token === "string") {
      const decoded = jwtDecode<TokenPayload>(token);
      playerId = decoded.sub;
    }
  } catch (err) {
    console.error("❌ Failed to decode token:", err);
  }

  const [board, setBoard] = useState<Square[]>([]);
  const [turn, setTurn] = useState<"Player1" | "Player2">("Player1");
  const [winner, setWinner] = useState<string | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [movablePieces, setMovablePieces] = useState<number[]>([]);
  const [highlightedSquares, setHighlightedSquares] = useState<number[]>([]);

  const wsRef = useRef<WebSocket | null>(null);

  // ✅ Setup WebSocket only if token + playerId exist
  useEffect(() => {
    if (!token || !playerId) {
      console.warn("Skipping WS connection: no valid token/playerId");
      return;
    }

    const ws = new WebSocket(
      `ws://localhost:8000/ws/${gameId}?player_id=${playerId}&token=${token}`
    );

    ws.onopen = () => console.log("✅ Connected to WebSocket");
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.log("📩 WS message:", data);

      if (data.error === "Invalid token" || data.error === "Token expired") {
        onLogout();
        return;
      }
      if (data.type === "game_update") {
        setBoard(data.board);
        setTurn(data.turn);
      }
      if (data.type === "game_over") {
        setWinner(data.winner);
      }
    };
    ws.onclose = () => console.log("❌ Disconnected from WebSocket");

    wsRef.current = ws;
    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [gameId, token, playerId, onLogout]);

  // Handle square click
  const handleSquareClick = (idx: number) => {
    if (selected !== null) {
      wsRef.current?.send(
        JSON.stringify({
          action: "move",
          from_square: selected,
          to_square: idx,
        })
      );
      setSelected(null);
      setHighlightedSquares([]);
    } else {
      setSelected(idx);
      // TODO: highlight legal moves from backend
    }
  };

  return (
    <div className="h-screen flex flex-col items-center justify-center bg-neutral-900 text-white gap-6">
      <h1 className="text-3xl font-bold">Checkers Game</h1>

      {winner ? (
        <h2 className="text-2xl font-bold text-emerald-400">🎉 {winner} wins!</h2>
      ) : (
        <h2 className="text-2xl font-bold">
          Turn:{" "}
          <span
            className={turn === "Player1" ? "text-orange-600" : "text-gray-200"}
          >
            {turn}
          </span>
        </h2>
      )}

      <div
        className="grid grid-cols-8 grid-rows-8 w-[600px] h-[600px]
          border-8 border-neutral-800 rounded-lg shadow-2xl
          bg-gradient-to-br from-amber-700 via-yellow-800 to-yellow-900"
      >
        {board.map((sq) => {
          const isSelected = selected === sq.idx;
          const isMovable = movablePieces?.includes(sq.idx);
          const isHighlighted = highlightedSquares?.includes(sq.idx);

          return (
            <button
              key={sq.idx}
              onClick={() => handleSquareClick(sq.idx)}
              className={`aspect-square flex items-center justify-center
                ${sq.color === "Black"
                  ? "bg-gradient-to-br from-neutral-800 via-neutral-900 to-black"
                  : "bg-gradient-to-br from-amber-100 via-yellow-100 to-amber-200"}
                ${isSelected ? "ring-4 ring-emerald-400" : ""}
                ${isHighlighted ? "ring-4 ring-yellow-400" : ""}
                border hover:opacity-80 transition`}
            >
              {sq.piece && (
                <div
                  className={`relative w-14 h-14 rounded-full flex items-center justify-center
                    ${sq.piece.player === "Player1"
                      ? "bg-gradient-to-b from-red-600 via-red-700 to-red-900"
                      : "bg-gradient-to-b from-gray-400 via-gray-600 to-gray-900"}
                    ${sq.piece.king ? "ring-4 ring-yellow-400" : ""}
                    shadow-xl
                    ${isMovable ? "ring-2 ring-emerald-400 animate-pulse" : ""}
                  `}
                >
                  {/* Glossy shine overlay */}
                  <div className="absolute inset-0 rounded-full bg-gradient-to-t from-white/40 to-transparent opacity-70 pointer-events-none" />
                  {/* Inner shadow */}
                  <div className="absolute inset-1 rounded-full shadow-inner pointer-events-none" />
                  {sq.piece.king && (
                    <span className="text-black font-bold z-10">K</span>
                  )}
                </div>
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}
