import React, { useEffect, useRef, useState } from "react";
import { jwtDecode } from "jwt-decode";
import { WS_URL } from "../config";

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
  onBackToProfile: () => void;
}

interface TokenPayload {
  sub: string;
  exp?: number;
  iat?: number;
}

export default function Board({ gameId, token, onLogout, onBackToProfile }: BoardProps) {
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
  const [yourPlayer, setYourPlayer] = useState<"Player1" | "Player2" | null>(null);
  
  // Animation states
  const [animatingPiece, setAnimatingPiece] = useState<{
    fromIdx: number;
    toIdx: number;
    piece: Piece;
  } | null>(null);
  const [capturedPieces, setCapturedPieces] = useState<number[]>([]);
  const [isAnimating, setIsAnimating] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(true);
  const [audioContextInitialized, setAudioContextInitialized] = useState(false);
  const audioContextRef = useRef<AudioContext | null>(null);
  const boardRef = useRef<HTMLDivElement | null>(null);
  const [boardSize, setBoardSize] = useState<number>(0);

  const wsRef = useRef<WebSocket | null>(null);

  // Track board size for responsive animations
  useEffect(() => {
    const updateSize = () => {
      if (boardRef.current) {
        setBoardSize(boardRef.current.offsetWidth);
      }
    };
    updateSize();
    window.addEventListener('resize', updateSize);
    return () => window.removeEventListener('resize', updateSize);
  }, []);

  // Initialize audio context on first user interaction
  const initializeAudio = async () => {
    if (!audioContextRef.current) {
      try {
        audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)();
        if (audioContextRef.current.state === 'suspended') {
          await audioContextRef.current.resume();
        }
        setAudioContextInitialized(true);
        console.log('✅ Audio context initialized successfully');
      } catch (error) {
        console.warn('❌ Audio not supported:', error);
      }
    }
  };

  // Enhanced sound effects with multiple fallback strategies
  const playSound = async (type: 'move' | 'capture' | 'gameOver') => {
    if (!soundEnabled) {
      console.log('🔇 Sound disabled, skipping audio');
      return;
    }
    
    console.log(`🔊 Attempting to play sound: ${type}`);
    
    // Try Web Audio API first
    try {
      if (!audioContextInitialized) {
        console.log('🎵 Initializing audio context...');
        await initializeAudio();
      }
      
      const audioContext = audioContextRef.current;
      if (!audioContext) {
        throw new Error('Audio context not available');
      }

      if (audioContext.state === 'suspended') {
        console.log('🎵 Resuming suspended audio context...');
        await audioContext.resume();
      }

      console.log(`🎵 Audio context state: ${audioContext.state}`);
      
      const createTone = (frequency: number, duration: number, waveType: OscillatorType = 'sine', delay: number = 0) => {
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        oscillator.frequency.setValueAtTime(frequency, audioContext.currentTime + delay);
        oscillator.type = waveType;
        
        // Increased volume for better audibility
        gainNode.gain.setValueAtTime(0, audioContext.currentTime + delay);
        gainNode.gain.linearRampToValueAtTime(0.3, audioContext.currentTime + delay + 0.01);
        gainNode.gain.exponentialRampToValueAtTime(0.001, audioContext.currentTime + delay + duration);
        
        oscillator.start(audioContext.currentTime + delay);
        oscillator.stop(audioContext.currentTime + delay + duration);
        
        console.log(`🎵 Created tone: ${frequency}Hz for ${duration}s`);
      };

      switch (type) {
        case 'move':
          // Gentle slide sound
          createTone(600, 0.15);
          createTone(400, 0.1, 'sine', 0.05);
          break;
        case 'capture':
          // Sharp capture sound
          createTone(1000, 0.08, 'square');
          createTone(500, 0.15, 'sawtooth', 0.05);
          break;
        case 'gameOver':
          // Victory/defeat fanfare
          createTone(523, 0.3); // C
          createTone(659, 0.3, 'sine', 0.2); // E
          createTone(784, 0.4, 'sine', 0.4); // G
          break;
      }
      
      console.log(`✅ Successfully played sound: ${type}`);
      
    } catch (webAudioError) {
      console.warn('❌ Web Audio API failed:', webAudioError);
      
      // Fallback: Try HTML5 Audio with data URLs
      try {
        console.log('🔄 Falling back to HTML5 Audio...');
        
        const createBeep = (frequency: number, duration: number, volume: number = 0.3) => {
          const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
          const oscillator = audioContext.createOscillator();
          const gainNode = audioContext.createGain();
          
          oscillator.connect(gainNode);
          gainNode.connect(audioContext.destination);
          
          oscillator.frequency.value = frequency;
          oscillator.type = 'sine';
          
          gainNode.gain.setValueAtTime(volume, audioContext.currentTime);
          gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + duration);
          
          oscillator.start(audioContext.currentTime);
          oscillator.stop(audioContext.currentTime + duration);
        };
        
        // Simple fallback sounds
        switch (type) {
          case 'move':
            createBeep(440, 0.1, 0.2); // A note
            break;
          case 'capture':
            createBeep(880, 0.15, 0.3); // A note (higher octave)
            break;
          case 'gameOver':
            createBeep(523, 0.3, 0.3); // C note
            setTimeout(() => createBeep(659, 0.3, 0.3), 200); // E note
            break;
        }
        
        console.log(`✅ HTML5 Audio fallback successful: ${type}`);
        
      } catch (fallbackError) {
        console.warn('❌ HTML5 Audio fallback also failed:', fallbackError);
        
        // Last resort: Visual feedback
        console.log('🔄 Using visual feedback as final fallback...');
        document.body.style.backgroundColor = type === 'capture' ? '#ff6b6b' : '#4ecdc4';
        setTimeout(() => {
          document.body.style.backgroundColor = '';
        }, 100);
      }
    }
  };

  // Animation function to detect and animate board changes
  const animateBoardChange = (oldBoard: Square[], newBoard: Square[]) => {
    // Find moved pieces
    const movements: { fromIdx: number; toIdx: number; piece: Piece }[] = [];
    const captures: number[] = [];

    // Find pieces that disappeared (captured)
    oldBoard.forEach((oldSquare) => {
      if (oldSquare.piece) {
        const newSquare = newBoard.find(sq => sq.idx === oldSquare.idx);
        if (!newSquare?.piece) {
          captures.push(oldSquare.idx);
        }
      }
    });

    // Find pieces that moved
    newBoard.forEach((newSquare) => {
      if (newSquare.piece) {
        const oldSquare = oldBoard.find(sq => sq.idx === newSquare.idx);
        if (!oldSquare?.piece) {
          // This piece appeared here, find where it came from
          const sourceSquare = oldBoard.find(sq => 
            sq.piece?.player === newSquare.piece?.player && 
            sq.piece?.king === newSquare.piece?.king &&
            !newBoard.find(newSq => newSq.idx === sq.idx)?.piece
          );
          if (sourceSquare) {
            movements.push({
              fromIdx: sourceSquare.idx,
              toIdx: newSquare.idx,
              piece: newSquare.piece
            });
          }
        }
      }
    });

    if (movements.length > 0 || captures.length > 0) {
      setIsAnimating(true);
      setCapturedPieces(captures);
      
      // Play appropriate sound
      if (captures.length > 0) {
        playSound('capture');
      } else if (movements.length > 0) {
        playSound('move');
      }
      
      if (movements.length > 0) {
        setAnimatingPiece(movements[0]); // Animate first movement
        
        // Complete animation after delay
        setTimeout(() => {
          setBoard(newBoard);
          setAnimatingPiece(null);
          setCapturedPieces([]);
          setIsAnimating(false);
        }, 400); // 400ms animation duration
      } else {
        // Only captures, no movement
        setTimeout(() => {
          setBoard(newBoard);
          setCapturedPieces([]);
          setIsAnimating(false);
        }, 300);
      }
    } else {
      // No animations needed
      setBoard(newBoard);
    }
  };

  // ✅ Setup WebSocket only if token + playerId exist
  useEffect(() => {
    if (!token || !playerId) {
      console.warn("Skipping WS connection: no valid token/playerId");
      return;
    }

    const ws = new WebSocket(
      `${WS_URL}/ws/${gameId}?player_id=${playerId}&token=${token}`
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
        // Detect piece movement for animation
        if (board.length > 0) {
          animateBoardChange(board, data.board);
        } else {
          // First load, no animation
          setBoard(data.board);
        }
        setTurn(data.turn);
        if (data.your_player) {
          setYourPlayer(data.your_player);
        }
      }
      if (data.type === "game_over") {
        setWinner(data.winner);
        // Play game over sound
        setTimeout(() => playSound('gameOver'), 200); // Slight delay for dramatic effect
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
  const handleSquareClick = async (idx: number) => {
    // Initialize audio on first user interaction
    if (!audioContextInitialized) {
      await initializeAudio();
    }
    
    // Prevent clicks during animation
    if (isAnimating) return;
    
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
    <div className="min-h-screen flex flex-col items-center justify-center bg-neutral-900 text-white gap-6 py-4">
      {/* Header with player info and back button */}
      <div className="flex items-center justify-between w-[90vmin] max-w-[640px] px-2">
        <button
          onClick={onBackToProfile}
          className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          ← Back to Profile
        </button>
        <h1 className="text-3xl font-bold">Checkers Game</h1>
        <div className="flex gap-2">
          {/* Test Sound Button */}
          <button
            onClick={async () => {
              console.log('🧪 Testing sound system...');
              if (!audioContextInitialized) {
                await initializeAudio();
              }
              await playSound('move');
              setTimeout(() => playSound('capture'), 300);
              setTimeout(() => playSound('gameOver'), 600);
            }}
            className="px-3 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded transition-colors"
            title="Test all sounds"
          >
            🧪
          </button>
          {/* Sound Toggle Button */}
          <button
            onClick={async () => {
              if (!audioContextInitialized) {
                await initializeAudio();
              }
              setSoundEnabled(!soundEnabled);
              // Test sound when enabling
              if (!soundEnabled) {
                setTimeout(() => playSound('move'), 100);
              }
            }}
            className={`px-4 py-2 rounded transition-colors ${
              soundEnabled 
                ? "bg-green-600 hover:bg-green-700" 
                : "bg-gray-600 hover:bg-gray-700"
            } text-white`}
            title={soundEnabled ? "Mute sounds" : "Enable sounds"}
          >
            {soundEnabled ? "🔊" : "🔇"}
          </button>
        </div>
      </div>

      {/* Audio Status Indicator */}
      <div className="text-center text-sm text-gray-400">
        Audio Status: 
        <span className={`ml-1 ${audioContextInitialized ? 'text-green-400' : 'text-yellow-400'}`}>
          {audioContextInitialized ? '✓ Ready' : '⚠ Click test button to enable'}
        </span>
        {audioContextRef.current && (
          <span className="ml-2 text-blue-400">
            Context: {audioContextRef.current.state}
          </span>
        )}
      </div>

      {/* Player identification */}
      {yourPlayer && (
        <div className="text-center">
          <p className="text-lg">You are: 
            <span className={`font-bold ml-2 ${yourPlayer === "Player1" ? "text-red-400" : "text-gray-400"}`}>
              {yourPlayer} {yourPlayer === "Player1" ? "(Red)" : "(Gray)"}
            </span>
          </p>
        </div>
      )}

      {/* Game status */}
      {winner ? (
        <div className="text-center">
          <h2 className="text-2xl font-bold text-emerald-400 mb-4">
            🎉 {winner === yourPlayer ? "You Win!" : winner === "Draw" ? "It's a Draw!" : "You Lose!"} 
          </h2>
          <button
            onClick={onBackToProfile}
            className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 text-lg"
          >
            Back to Profile
          </button>
        </div>
      ) : (
        <h2 className="text-2xl font-bold">
          Turn:{" "}
          <span className={turn === "Player1" ? "text-red-400" : "text-gray-400"}>
            {turn} {turn === yourPlayer ? "(Your Turn)" : "(Opponent's Turn)"}
          </span>
        </h2>
      )}

      <div
        ref={boardRef}
        className="relative grid grid-cols-8 grid-rows-8 w-[90vmin] h-[90vmin] max-w-[640px] max-h-[640px]
          border-8 border-neutral-800 rounded-lg shadow-2xl
          bg-gradient-to-br from-amber-700 via-yellow-800 to-yellow-900"
      >
        {board.map((sq) => {
          const isSelected = selected === sq.idx;
          const isMovable = movablePieces?.includes(sq.idx);
          const isHighlighted = highlightedSquares?.includes(sq.idx);
          const isCaptured = capturedPieces.includes(sq.idx);
          
          // Hide piece if it's being animated from this square
          const isAnimatingFrom = animatingPiece?.fromIdx === sq.idx;
          const showPiece = sq.piece && !isAnimatingFrom;

          return (
            <button
              key={sq.idx}
              onClick={() => handleSquareClick(sq.idx)}
              className={`aspect-square flex items-center justify-center relative
                ${sq.color === "Black"
                  ? "bg-gradient-to-br from-neutral-800 via-neutral-900 to-black"
                  : "bg-gradient-to-br from-amber-100 via-yellow-100 to-amber-200"}
                ${isSelected ? "ring-4 ring-emerald-400" : ""}
                ${isHighlighted ? "ring-4 ring-yellow-400" : ""}
                border hover:opacity-80 transition-all duration-200`}
            >
              {showPiece && sq.piece && (
                <div
                  className={`relative w-[70%] h-[70%] rounded-full flex items-center justify-center
                    ${sq.piece.player === "Player1"
                      ? "bg-gradient-to-b from-red-600 via-red-700 to-red-900"
                      : "bg-gradient-to-b from-gray-400 via-gray-600 to-gray-900"}
                    ${sq.piece.king ? "ring-4 ring-yellow-400" : ""}
                    shadow-xl
                    ${isMovable ? "ring-2 ring-emerald-400 animate-pulse" : ""}
                    ${isCaptured ? "animate-pulse opacity-50" : ""}
                    transition-all duration-300
                  `}
                >
                  {/* Glossy shine overlay */}
                  <div className="absolute inset-0 rounded-full bg-gradient-to-t from-white/40 to-transparent opacity-70 pointer-events-none" />
                  {/* Inner shadow */}
                  <div className="absolute inset-1 rounded-full shadow-inner pointer-events-none" />
                  {sq.piece.king && (
                    <span className="text-yellow-300 font-bold z-10 text-xs">👑</span>
                  )}
                </div>
              )}
            </button>
          );
        })}
        
        {/* Animated piece overlay */}
        {animatingPiece && (() => {
          const size = boardSize || 600;
          const cell = size / 8;
          const pieceSize = cell * 0.7; // match 70% of cell
          const fromCol = animatingPiece.fromIdx % 8;
          const fromRow = Math.floor(animatingPiece.fromIdx / 8);
          const toCol = animatingPiece.toIdx % 8;
          const toRow = Math.floor(animatingPiece.toIdx / 8);
          const offset = (cell - pieceSize) / 2;
          return (
            <div
              className="absolute rounded-full flex items-center justify-center z-20 pointer-events-none transition-transform duration-400 ease-in-out"
              style={{
                width: `${pieceSize}px`,
                height: `${pieceSize}px`,
                left: `${fromCol * cell + offset}px`,
                top: `${fromRow * cell + offset}px`,
                transform: `translate(${(toCol - fromCol) * cell}px, ${(toRow - fromRow) * cell}px)`,
              }}
            >
              <div
                className={`w-full h-full rounded-full flex items-center justify-center
                  ${animatingPiece.piece.player === "Player1"
                    ? "bg-gradient-to-b from-red-600 via-red-700 to-red-900"
                    : "bg-gradient-to-b from-gray-400 via-gray-600 to-gray-900"}
                  ${animatingPiece.piece.king ? "ring-4 ring-yellow-400" : ""}
                  shadow-2xl scale-110
                `}
              >
                {/* Glossy shine overlay */}
                <div className="absolute inset-0 rounded-full bg-gradient-to-t from-white/40 to-transparent opacity-70 pointer-events-none" />
                {/* Inner shadow */}
                <div className="absolute inset-1 rounded-full shadow-inner pointer-events-none" />
                {animatingPiece.piece.king && (
                  <span className="text-yellow-300 font-bold z-10 text-xs">👑</span>
                )}
              </div>
            </div>
          );
        })()}
      </div>
    </div>
  );
}
