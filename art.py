def hall():
    s='<svg viewBox="0 0 420 235" xmlns="http://www.w3.org/2000/svg"><circle cx="274" cy="110" r="92" fill="#e9ac70" opacity=".25"/><g stroke="#f2c493" fill="none" opacity=".85">'
    for i in range(10):
        s+=f'<path d="M{10+i*5} {210-i*6} Q 250 {130-i*7} 440 {195-i*8}" opacity=".22"/>'
    s+='<g fill="#63361f"><path d="M78 115 L235 35 392 115Z"/><path d="M96 110 L235 44 374 110Z"/><path d="M128 103 L235 53 342 103Z"/><path d="M90 116h290v12H90zM235 35V5l40 9-40 8"/><circle cx="235" cy="84" r="13"/>'
    for x in range(102,370,35):
        s+=f'<path d="M{x} 129h21v6h-3v66h4v7h-23v-7h4v-66h-3z"/>'
        for j in [8,11,14]:s+=f'<path d="M{x+j} 137v62" opacity=".55"/>'
    for j in range(4):s+=f'<rect x="{91-8*j}" y="{208+j*7}" width="{286+16*j}" height="7"/>'
    return s+'</g></g></svg>'
