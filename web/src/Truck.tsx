// Orthographic tractor drawing. Highlighted lines are illustrative, not sensor locations.
function Wheel({ x }: { x: number }) {
  return (
    <g transform={`translate(${x} 182)`}>
      <circle r="42" fill="#0d282d" strokeWidth="2" />
      <circle r="38" strokeDasharray="2 2" strokeWidth="2.7" />
      <circle r="34" strokeWidth=".8" />
      <circle r="26" fill="url(#metal)" strokeWidth="1.7" />
      <circle r="22.5" />
      <circle r="13" fill="#183c42" />
      <circle r="7" strokeWidth="1.8" />
      {Array.from({ length: 10 }, (_, i) => (
        <g key={i} transform={`rotate(${i * 36})`}>
          <circle cx={18} r={2.25} fill="#102b30" />
          <circle cx="10" r="1" fill="#aaccc9" />
        </g>
      ))}
    </g>
  );
}
export function Truck() {
  return (
    <svg className="truck" viewBox="0 0 590 258" aria-hidden="true">
      <defs>
        <linearGradient id="glass" x2="1" y2="1">
          <stop stopColor="#0d242a" />
          <stop offset="1" stopColor="#30575d" />
        </linearGradient>
        <linearGradient id="metal" x2=".3" y2="1">
          <stop stopColor="#457077" stopOpacity=".84" />
          <stop offset="1" stopColor="#19383e" />
        </linearGradient>
        <pattern id="grid" width="23" height="23" patternUnits="userSpaceOnUse">
          <path
            d="M0 23V0h23"
            fill="none"
            stroke="#81cec5"
            strokeOpacity=".18"
          />
          <circle r="1" fill="#bbf5eb" opacity=".3" />
        </pattern>
      </defs>
      <path fill="url(#grid)" d="M0 0h590v258H0z" />
      <g stroke="#8ee6d7" opacity=".4" strokeWidth=".75" fill="none">
        <path
          d="M20 225h552M62 15v220m443-220v220M34 38h502M20 182h535"
          strokeDasharray="5 6"
        />
        <path d="M35 222V39m-5 5 10-10m-10 194 10-10M62 238h443m-438-5-10 10m453-10-10 10" />
        {Array.from({ length: 35 }, (_, i) => (
          <path key={i} d={`M${70 + i * 12} 238v${i % 5 == 0 ? -5 : -2}`} />
        ))}
      </g>
      <g
        fill="#16383e"
        stroke="#97bcbf"
        strokeWidth="1.25"
        strokeLinejoin="round"
        strokeLinecap="round"
      >
        <path
          d="M68 178h427v16H68zM93 156h405v13H93zM180 144h309v13H180z"
          fill="#122d33"
        />
        <path d="M199 128h34v42h-34zM426 143l8-13h56l7 16zM368 142l-8-11h-9l-5 11M348 131h72l8 3-5 4h-63z" />
        <path d="M240 67v57l18 13v13h19v-18l-22-17V67zM241 70h14V42l-14 3z" />
        <path d="M265 146v-34h18l7 20v14zm24-17h39v17h-39z" />
        <path
          d="M62 173v-54l5-44 10-15 5-19 35-12h97l13 3v107l-17 12h-37l-23-15-39 6-16 31Z"
          fill="url(#metal)"
          stroke="#bad9d8"
          strokeWidth="1.7"
        />
        <path d="M73 66l13-21q2-6 10-8l24-11 60-7 47 5v8l-113 1-28 13-5 19zM190 34v101m6-100v98m23-95v87" />
        <path d="M83 47h101v18H76zm15-7 22-4h62v6h-76z" />
        <path d="M74 71h111v65H94m-31-16h43m-43 5h36m-36 6h30M67 77h9l-5 37h-8z" />
        <path
          d="M88 73h71v41h-26l-18-9H83z"
          fill="url(#glass)"
          stroke="#c1dfdf"
        />
        <path d="M166 73h16v41h-16zM200 45h14v47h-14z" fill="url(#glass)" />
        <path
          d="M95 76l-4 26h25l19 9h21V76zM94 118h87M133 133h48m-21-9h13v3h-13zM115 106l3-32m57 1v36"
          fill="none"
          strokeWidth=".8"
        />
        <path d="M83 68v64m0-47H73v17h8m-3 5h-6v8h6zm2-26 7-6M185 59h-29m18-6h10M65 136h28l-5 15H63zm1 4h20m-20 4h19m-20 4h17M68 153h15v14H68z" />
        <path
          d="M60 170h33l-4 18H59v-11zM61 176h25l-1 6H61zM92 183l4-22 22-22h45l18 10 14 33h-10l-12-27-13-9h-39l-17 18-4 19z"
          fill="url(#metal)"
        />
        <path d="M75 186v9h17l4-9M190 190v-43h29v46zM194 154h23m-23 6h23m-23 7h23m-23 7h23m-23 7h23" />
        <rect
          x="225"
          y="152"
          width="96"
          height="47"
          rx="8"
          fill="url(#metal)"
        />
        <path d="M235 153v45m6-45v45m61-45v45m6-45v45M249 155v-5h22v5zm10 40h29m-65-34h98m-98 28h98" />
        <path d="M322 180l5-25 16-14h132l23 13 9 30-7 2-10-28-17-10H345l-13 12-4 20zM504 164h11v15h-9M498 185h10v20h-8z" />
        <path d="M393 156h27v34h-27zM393 161h27m-27 6h27m-27 6h27" />
        <Wheel x={141} />
        <Wheel x={366} />
        <Wheel x={457} />
      </g>
      <g fill="none" stroke="#88efbc" strokeWidth="2" strokeLinejoin="round">
        <path d="M125 131h42l18 10h52l19-9h56l16 8h136l21 8M142 131v11m225-2v8m90-8v8M235 141v24h15m46 0h21l10-25" />
        <rect x="250" y="156" width="46" height="19" rx="8" fill="#275755" />
        <path d="M258 157v17m30-17v17" />
        <path
          strokeWidth="1"
          d="M274 165l48-80h44M464 140l43-50h35M142 131l-18-32H99"
          strokeDasharray="3 3"
        />
        {[
          [142, 131],
          [274, 165],
          [464, 140],
        ].map(([x, y]) => (
          <g key={x}>
            <circle cx={x} cy={y} r={10} opacity=".35" />
            <circle cx={x} cy={y} r={4.5} fill="#9dffbe" stroke="#123b3b" />
          </g>
        ))}
      </g>
      <g
        fill="#9cf9c9"
        fontFamily="IBM Plex Mono,monospace"
        fontSize="10"
        letterSpacing="1"
      >
        <text x="370" y="88">
          APS
        </text>
        <text x="507" y="85">
          02
        </text>
      </g>
    </svg>
  );
}
