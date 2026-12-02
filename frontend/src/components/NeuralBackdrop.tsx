interface NeuralNode {
  x: number;
  y: number;
  r: number;
}

const NODES: NeuralNode[] = [
  { x: 110, y: 150, r: 2.6 },
  { x: 250, y: 90, r: 2 },
  { x: 390, y: 180, r: 2.4 },
  { x: 540, y: 110, r: 1.8 },
  { x: 700, y: 200, r: 2.8 },
  { x: 860, y: 120, r: 2 },
  { x: 1010, y: 210, r: 2.4 },
  { x: 1160, y: 130, r: 1.8 },
  { x: 1320, y: 220, r: 2.6 },
  { x: 180, y: 320, r: 2 },
  { x: 330, y: 300, r: 2.8 },
  { x: 500, y: 330, r: 2 },
  { x: 660, y: 300, r: 2.2 },
  { x: 820, y: 340, r: 2.8 },
  { x: 980, y: 320, r: 2 },
  { x: 1140, y: 350, r: 2.4 },
  { x: 1300, y: 340, r: 2 },
  { x: 150, y: 470, r: 2.2 },
  { x: 320, y: 470, r: 2 },
  { x: 520, y: 500, r: 2.8 },
  { x: 720, y: 480, r: 2 },
  { x: 920, y: 510, r: 2.4 },
  { x: 1120, y: 490, r: 2 },
  { x: 1310, y: 500, r: 2.6 },
  { x: 240, y: 650, r: 2 },
  { x: 460, y: 640, r: 2.6 },
  { x: 700, y: 660, r: 2 },
  { x: 940, y: 640, r: 2.4 },
  { x: 1180, y: 660, r: 2 },
  { x: 1360, y: 700, r: 2.6 },
];

const EDGES: Array<[number, number]> = [
  [0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8],
  [0, 9], [1, 9], [2, 10], [3, 10], [3, 11], [4, 11], [5, 12], [5, 13],
  [6, 13], [7, 14], [7, 15], [8, 15], [8, 16], [9, 10], [10, 11], [11, 12],
  [12, 13], [13, 14], [14, 15], [15, 16], [9, 17], [10, 17], [10, 18], [11, 18],
  [11, 19], [12, 19], [12, 20], [13, 20], [13, 21], [14, 21], [14, 22], [15, 22],
  [15, 23], [16, 23], [17, 18], [18, 19], [19, 20], [20, 21], [21, 22], [22, 23],
  [17, 24], [18, 24], [18, 25], [19, 25], [19, 26], [20, 26], [20, 27], [21, 27],
  [21, 28], [22, 28], [22, 29], [23, 29],
];

export function NeuralBackdrop() {
  return (
    <div className="neural-backdrop" aria-hidden="true">
      <svg viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice">
        <defs>
          <radialGradient id="neural-glow" cx="50%" cy="0%" r="85%">
            <stop offset="0%" stopColor="rgba(201, 169, 106, 0.20)" />
            <stop offset="55%" stopColor="rgba(201, 169, 106, 0.04)" />
            <stop offset="100%" stopColor="rgba(201, 169, 106, 0)" />
          </radialGradient>
          <linearGradient id="neural-line" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="rgba(201, 169, 106, 0.30)" />
            <stop offset="100%" stopColor="rgba(201, 169, 106, 0.04)" />
          </linearGradient>
        </defs>

        <rect width="1440" height="900" fill="url(#neural-glow)" />

        <g stroke="url(#neural-line)" strokeWidth="1">
          {EDGES.map(([from, to], index) => {
            const start = NODES[from];
            const end = NODES[to];
            return (
              <line key={index} x1={start.x} y1={start.y} x2={end.x} y2={end.y} />
            );
          })}
        </g>

        <g>
          {NODES.map((node, index) => (
            <circle
              key={index}
              cx={node.x}
              cy={node.y}
              r={node.r}
              className="neural-node"
              style={{ animationDelay: `${(index % 7) * 0.8}s` }}
            />
          ))}
        </g>
      </svg>
    </div>
  );
}
