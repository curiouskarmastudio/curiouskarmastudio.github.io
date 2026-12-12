"""Bolt, the original brand mascot, drawn as inline SVG."""
from __future__ import annotations

from .markup import esc

_NS = 'xmlns="http://www.w3.org/2000/svg"'

# Head drawn in a 64x64 box; reused for the favicon and the full mascot.
_HEAD = (
    '<line x1="32" y1="5" x2="32" y2="14" stroke="#f5c542" stroke-width="3" stroke-linecap="round"/>'
    '<circle cx="32" cy="5" r="4" fill="#ff9933"/>'
    '<rect x="3" y="28" width="7" height="13" rx="3" fill="#f5c542"/>'
    '<rect x="54" y="28" width="7" height="13" rx="3" fill="#f5c542"/>'
    '<rect x="9" y="14" width="46" height="40" rx="13" fill="#2a2370" stroke="#ff9933" stroke-width="3"/>'
    '<rect x="14" y="19" width="36" height="22" rx="9" fill="#17123d"/>'
    '<circle cx="24" cy="30" r="6.5" fill="#2bd4a0"/><circle cx="40" cy="30" r="6.5" fill="#2bd4a0"/>'
    '<circle cx="26" cy="28.5" r="2.4" fill="#17123d"/><circle cx="42" cy="28.5" r="2.4" fill="#17123d"/>'
    '<path d="M23 46 Q32 52 41 46" fill="none" stroke="#f4f0e6" stroke-width="2.6" stroke-linecap="round"/>'
    '<circle cx="15" cy="46" r="2" fill="#ff9933"/><circle cx="49" cy="46" r="2" fill="#ff9933"/>'
)


def favicon_svg() -> str:
    """Standalone SVG favicon: Bolt's head on an indigo tile."""
    return (f'<svg {_NS} viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#17123d"/>'
            f'<g transform="translate(4 5) scale(.88)">{_HEAD}</g></svg>')


def bolt_svg(label: str = "Bolt, the friendly robot mascot", css_class: str = "bolt") -> str:
    """Full-body Bolt, waving, as an accessible inline SVG."""
    return (
        f'<svg {_NS} class="{esc(css_class)}" viewBox="0 0 200 236" role="img" aria-label="{esc(label)}">'
        '<ellipse cx="100" cy="228" rx="52" ry="6" fill="#000" opacity=".25"/>'
        '<rect x="70" y="196" width="18" height="28" rx="8" fill="#2a2370" stroke="#ff9933" stroke-width="3"/>'
        '<rect x="112" y="196" width="18" height="28" rx="8" fill="#2a2370" stroke="#ff9933" stroke-width="3"/>'
        '<rect x="34" y="146" width="18" height="46" rx="9" fill="#2a2370" stroke="#ff9933" stroke-width="3"/>'
        '<g class="bolt-wave"><rect x="148" y="108" width="18" height="46" rx="9" fill="#2a2370" '
        'stroke="#ff9933" stroke-width="3" transform="rotate(-24 157 150)"/>'
        '<circle cx="171" cy="106" r="8" fill="#f5c542"/></g>'
        '<rect x="56" y="140" width="88" height="62" rx="18" fill="#2a2370" stroke="#ff9933" stroke-width="3"/>'
        '<rect x="76" y="152" width="48" height="38" rx="9" fill="#17123d" stroke="#2bd4a0" stroke-width="2"/>'
        '<polygon points="102,156 88,174 98,174 94,188 112,168 102,168" fill="#f5c542"/>'
        f'<g transform="translate(36 6) scale(2)">{_HEAD}</g>'
        '</svg>'
    )


def bolt_icon(size: int = 36) -> str:
    """Small decorative Bolt head for the header."""
    return (f'<svg {_NS} class="bolt-icon" width="{int(size)}" height="{int(size)}" '
            f'viewBox="0 0 64 64" aria-hidden="true" focusable="false">{_HEAD}</svg>')
