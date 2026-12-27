"""장르 그림과 순서 그림. 모두 직접 그린 SVG입니다. c = 장르 색, k = 어두운 선, w = 밝은 면"""
A = {
'h': '<path class="k" d="M18 96V22q32-22 64 0v74z"/><path class="w" d="M34 90V52q0-22 17-22t17 22v38l-8-7-9 7-9-7z"/><circle class="k" cx="45" cy="52" r="4"/><circle class="k" cx="58" cy="52" r="4"/><ellipse class="k" cx="51" cy="65" rx="4" ry="6"/><circle class="c" cx="76" cy="62" r="3"/>',
'm': '<path class="w" d="M14 20h46v62H14z"/><path class="l" d="M22 32h30M22 42h22M22 52h26"/><circle class="k" cx="60" cy="54" r="24"/><circle class="c" cx="60" cy="54" r="18"/><path class="s" d="M50 60q0-14 10-14t10 14M55 63q0-10 5-10t5 10"/><path class="k" d="M75 70l16 17-6 6-17-16z"/>',
't': '<path class="k" d="M12 14h76v72H12z"/><path class="c" d="M18 20h30v60H18zM52 20h30v60H52z"/><path class="k" d="M50 80V56q-9-3-9-13 0-12 11-12t11 12q0 10-9 13 18 2 20 24z"/><path class="w" d="M18 20h30L18 52zM82 80V60L66 80z" opacity=".35"/>',
's': '<circle class="c" cx="52" cy="50" r="26"/><path class="k" d="M30 40q22 10 44-4M28 56q24 12 49 2" fill="none" style="fill:none;stroke-width:5"/><ellipse class="s" cx="52" cy="50" rx="44" ry="12" transform="rotate(-22 52 50)" style="stroke-width:5"/><circle class="w" cx="18" cy="22" r="3"/><circle class="w" cx="82" cy="84" r="2.500"/><circle class="w" cx="88" cy="20" r="2"/>',
'f': '<circle class="w" cx="68" cy="30" r="18"/><circle class="b" cx="76" cy="25" r="16"/><path class="k" d="M20 84V44l8-14 8 14v12h10V38l9-16 9 16v18h8V48l8-12 8 12v36z"/><path class="c" d="M46 84V70q7-10 14 0v14zM26 48h5v8h-5zM52 42h6v8h-6z"/><path class="w" d="M18 14l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
'e': '<path class="w" d="M12 32h76v50H12z"/><path class="k" d="M12 32l38 30 38-30v6L50 69 12 38z"/><path class="c" d="M50 60C22 40 32 16 50 30c18-14 28 10 0 30z"/>',
'c': '<path class="c" d="M16 26q34-14 68 0 2 56-34 62Q14 82 16 26z"/><path class="k" d="M28 42q8-8 16 0-8 6-16 0zM56 42q8-8 16 0-8 6-16 0zM30 58q20 8 40 0-4 20-20 20T30 58z"/><path class="w" d="M36 62q14 4 28 0-3 6-14 6t-14-6z"/>',
'a': '<path class="k" d="M6 86l28-50 16 26 12-20 32 44z"/><path class="w" d="M34 36l10 17-10 6-9-7zM62 42l10 14-9 5-8-7z"/><circle class="c" cx="74" cy="24" r="14"/><path class="w" d="M74 13l4 11-4 11-4-11z"/><path class="s" d="M18 86q16-16 30-10t34 6" style="stroke-dasharray:5 5"/>',
'i': '<path class="k" d="M10 18h80v64H10z"/><path class="c" d="M10 30l80 20v4L10 34zM10 66l80-34v4L10 70z"/><path class="w" d="M38 82q0-20 6-26-4-4-4-10 0-10 10-10t10 10q0 6-4 10 8 6 8 26z"/><path class="k" d="M40 44h20v5H40z"/>',
'p': '<path class="w" d="M14 14h30v12q12-6 12 6t-12 6v12H32q6 12-6 12t-6-12h-6z"/><path class="k" d="M42 58q0-16 16-16t16 16h-7q0-9-9-9t-9 9z"/><path class="c" d="M34 56h48v32H34z"/><circle class="k" cx="58" cy="69" r="5"/><path class="k" d="M55 70h6l2 11H53z"/>',
'x': '<path class="c" d="M10 24h28l8 10h44v50H10z"/><path class="w" d="M18 42h64v34H18z"/><path class="k" d="M42 52q0-8 9-8t9 8q0 5-6 8v4h-6v-7q6-2 6-5 0-3-3-3t-3 3zM48 67h6v6h-6z"/>',
}
S = {
's1': '<path class="w" d="M16 22h68v62H16z"/><path class="c" d="M16 22h68v16H16z"/><path class="k" d="M30 14h6v16h-6zM64 14h6v16h-6zM26 48h10v8H26zM45 48h10v8H45zM64 48h10v8H64zM26 64h10v8H26z"/><path class="c" d="M45 63l7 7 16-16 5 5-21 22-12-12z"/>',
's2': '<path class="k" d="M12 88V30h34v58z"/><path class="c" d="M18 38h9v10h-9zM32 38h9v10h-9zM18 56h9v10h-9zM32 56h9v10h-9z"/><circle class="w" cx="68" cy="44" r="22"/><path class="s" d="M68 30v15l10 6" style="stroke:var(--k);stroke-width:4"/><path class="c" d="M50 80h38v8H50z"/>',
's3': '<path class="k" d="M14 12h72v76H14z"/><path class="c" d="M20 18h28v64H20z"/><path class="w" d="M52 18h28v64H52z"/><path class="k" d="M26 26h16v4H26zM26 34h16v4H26zM40 50h4v10h-4zM60 34h12v22H60z"/><path class="c" d="M62 37h8v14h-8z"/>',
's4': '<path class="k" d="M12 88V18h40v70z"/><path class="c" d="M18 24h28v58H18z"/><circle class="k" cx="40" cy="54" r="3"/><path class="w" d="M46 52l42-22v46z" opacity=".5"/><circle class="w" cx="68" cy="42" r="9"/><path class="w" d="M55 88q0-34 13-34t13 34z"/>',
's5': '<path class="c" d="M50 12q24 0 24 24 0 14-12 24v10H38V60Q26 50 26 36q0-24 24-24z"/><path class="w" d="M38 72h24v6H38zM42 80h16v6H42z"/><path class="s" d="M42 40l8 8 8-8M50 48v18" style="stroke:var(--k);stroke-width:4"/>',
's6': '<path class="k" d="M22 88V14h56v74z"/><path class="w" d="M30 22h40v66H30z"/><path class="c" d="M30 22l26 10v56H30z"/><circle class="k" cx="50" cy="60" r="3"/><path class="c" d="M78 88h16l-16-16z"/><path class="w" d="M86 20l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
}
I = {
'lock': '<path d="M5 8V6a4 4 0 0 1 8 0v2h2v9H3V8zm2 0h4V6a2 2 0 0 0-4 0z"/>', 'ghost': '<path fill-rule="evenodd" d="M3 17V8a6 6 0 0 1 12 0v9l-2-2-2 2-2-2-2 2-2-2zm3.500-10a1.200 1.200 0 1 0 0 2.400 1.200 1.200 0 0 0 0-2.400zm5 0a1.200 1.200 0 1 0 0 2.400 1.200 1.200 0 0 0 0-2.400z"/>',
'home': '<path d="M9 2l7 6v8h-5v-5H7v5H2V8z"/>', 'find': '<path fill-rule="evenodd" d="M8 2a6 6 0 0 1 4.800 9.600l3.700 3.700-1.400 1.400-3.700-3.700A6 6 0 1 1 8 2zm0 2a4 4 0 1 0 0 8 4 4 0 0 0 0-8z"/>',
'map': '<path fill-rule="evenodd" d="M9 1a6 6 0 0 1 6 6c0 4-6 10-6 10S3 11 3 7a6 6 0 0 1 6-6zm0 3.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z"/>', 'save': '<path d="M4 2h10v15l-5-4-5 4z"/>', 'log': '<path fill-rule="evenodd" d="M3 2h12v14H3zm3 3v1.500h6V5zm0 3v1.500h6V8zm0 3v1.500h4V11z"/>',
}
def sprite():
    f = lambda d, n, v: ''.join(f'<symbol id="{n}{k}" viewBox="0 0 {v} {v}">{s}</symbol>' for k, s in d.items())
    return '<svg xmlns="http://www.w3.org/2000/svg">' + f(A, 'g-', 100) + f(S, '', 100) + f(I, 'i-', 18) + '</svg>'
CSS = '<style>.c{fill:var(--c2,#8a6a22)}.k{fill:var(--k,#1b1d24)}.w{fill:#f6efe0}.b{fill:var(--c1,#c9a44c)}.l{fill:none;stroke:var(--k,#1b1d24);stroke-width:4}.s{fill:none;stroke:#f6efe0;stroke-width:4}</style>'
def full(): return sprite().replace('<svg xmlns="http://www.w3.org/2000/svg">', '<svg xmlns="http://www.w3.org/2000/svg">' + CSS)
