"""
components.py
Small functions that build HTML snippets for the interface
(DNA helix, banner, ring, cards, swipeable carousels, motif highlight).
They only build text; app.py shows them with st.markdown.
No biology logic here: all numbers are passed in.

IMPORTANT: Streamlit treats lines that start with 4 spaces as a code block,
so every snippet is joined into one line without indentation.
"""

import base64
import html

from theme import NUCLEOTIDE_COLORS


HELIX_SECONDS = 7            # one full turn (the same number is used in theme.py)
PARTNERS = {"A": "T", "T": "A", "G": "C", "C": "G"}      # only used to colour the rungs


def dna_helix_html(bases):
    """Build the animated 3D double helix: one row (base pair) per letter in bases.

    Left half of a rung = colour of the base, right half = colour of its partner.
    Every row starts its animation a little later (negative delay),
    so together the rows form a twisting helix.
    """
    parts = ['<div class="helix"><div class="helix-glow"></div><div class="helix-body">']
    for row in range(len(bases)):
        left_color = NUCLEOTIDE_COLORS[bases[row]]
        right_color = NUCLEOTIDE_COLORS[PARTNERS[bases[row]]]
        delay = round(-row * HELIX_SECONDS / 15, 2)              # 15 rows = one full turn
        partner_delay = round(delay - HELIX_SECONDS / 2, 2)      # the partner is half a turn away
        parts.append('<div class="base-pair"><div class="rung" style="animation-delay:' + str(delay)
                     + 's;background:linear-gradient(90deg,' + left_color + ' 50%,' + right_color + ' 50%)"></div>'
                     + '<div class="bead bead-a" style="animation-delay:' + str(delay) + 's"></div>'
                     + '<div class="bead bead-b" style="animation-delay:' + str(partner_delay) + 's"></div></div>')
    parts.append('</div></div>')
    return "".join(parts)


def dna_air_html(count=18):
    """Big faint letters A, T, G, C floating up behind the page."""
    parts = ['<div class="dna-air">']
    for number in range(count):
        base = "ATGC"[number % 4]
        left = (number * 37 + 4) % 100                 # spread over the width (in %)
        size = 20 + (number * 13) % 34                 # 20 to 53 pixels
        delay = -(number * 7) % 22                     # start at different moments
        parts.append('<i style="left:' + str(left) + '%;font-size:' + str(size) + 'px;color:'
                     + NUCLEOTIDE_COLORS[base] + ';animation-delay:-' + str(delay) + 's">' + base + '</i>')
    return "".join(parts) + '</div>'


def codon_ribbon_html(codons):
    """Sliding ribbon. codons = list of (codon, amino acid letter).
    The list is drawn twice, so the end joins the beginning without a jump."""
    track = ""
    for codon, amino_acid in codons:
        letters = ""
        for base in codon:
            letters += '<span style="color:' + NUCLEOTIDE_COLORS[base] + '">' + base + '</span>'
        track += '<div class="codon"><b>' + letters + '</b>' + amino_acid + '</div>'
    return '<div class="ribbon"><div class="ribbon-track">' + track + track + '</div></div>'


def login_hero_html(bases, codons):
    """Title, helix, codon ribbon and subtitle shown on the left of the login page."""
    return ('<div class="hero"><div class="hero-title">Read the code<br><em>of life.</em></div>'
            + dna_helix_html(bases)
            + '<div class="hero-sub">Upload a FASTA file and explore composition, GC content, '
            + 'translation, motifs and comparisons, all in one place.</div>'
            + codon_ribbon_html(codons) + '</div>')


# The app logo: a sunset-gradient square with a small DNA double helix drawn on it.
# (The same drawing is saved as assets/logo.png for the browser tab icon.)
LOGO_SVG = ('<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">'
            '<defs><linearGradient id="logo-gradient" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#b79ad8"/><stop offset="0.55" stop-color="#f4a3bd"/>'
            '<stop offset="1" stop-color="#ffc78f"/></linearGradient></defs>'
            '<rect width="32" height="32" rx="9" fill="url(#logo-gradient)"/>'
            '<g stroke="#2a1636" stroke-width="1.6" stroke-linecap="round" opacity="0.7">'
            '<line x1="13" y1="7" x2="19" y2="7"/><line x1="11.8" y1="10" x2="20.2" y2="10"/>'
            '<line x1="13" y1="13" x2="19" y2="13"/><line x1="13" y1="19" x2="19" y2="19"/>'
            '<line x1="11.8" y1="22" x2="20.2" y2="22"/><line x1="13" y1="25" x2="19" y2="25"/></g>'
            '<g fill="none" stroke="#2a1636" stroke-width="2.3" stroke-linecap="round">'
            '<path d="M16 4 C 20 6.5, 22 8, 22 10 C 22 12, 20 13.5, 16 16 C 12 18.5, 10 20, 10 22 C 10 24, 12 25.5, 16 28"/>'
            '<path d="M16 4 C 12 6.5, 10 8, 10 10 C 10 12, 12 13.5, 16 16 C 20 18.5, 22 20, 22 22 C 22 24, 20 25.5, 16 28"/>'
            '</g></svg>')


def brand_html():
    """App name with the DNA logo (used in the sidebar and on the login page)."""
    return '<div class="brand">' + LOGO_SVG + 'Helix</div>'


def user_chip_html(username):
    """Round avatar with the first letter of the name, plus the name."""
    first_letter = html.escape(username[0].upper())
    return ('<div class="user-chip"><div class="avatar">' + first_letter + '</div><div>'
            + '<div class="user-name">' + html.escape(username.capitalize()) + '</div>'
            + '<div class="user-role">Signed in</div></div></div>')


def greeting_html(greeting_word, username, subtitle):
    """Big greeting at the top of the dashboard, e.g. 'Good evening, Demo'."""
    return ('<div><div class="greeting">' + greeting_word + ', <span>'
            + html.escape(username.capitalize()) + '</span></div>'
            + '<div class="subtitle">' + html.escape(subtitle) + '</div></div>')


def page_header_html(title, subtitle):
    """Title and one-line explanation at the top of every page."""
    return ('<div class="page-title">' + title + '</div><div class="page-sub">' + subtitle + '</div>')


def section_title_html(title, note=""):
    """Smaller title for a part of a page, with an optional grey note next to it."""
    return '<div class="section-title">' + title + '<span>' + note + '</span></div>'


def feature_grid_html(features):
    """Cards explaining what the app can do. features = list of (title, text)."""
    cards = ""
    for title, text in features:
        cards += ('<div class="stat-card"><div class="user-name">' + title + '</div><div class="stat-note">'
                  + text + '</div></div>')
    return '<div class="feature-grid">' + cards + '</div>'


def banner_html(title, text, pill, bases):
    """The big banner on the Overview page. The helix is drawn from the user's own bases."""
    return ('<div class="banner">' + dna_helix_html(bases) + '<div class="banner-text"><span class="banner-pill">'
            + html.escape(pill) + '</span><div class="banner-title">' + html.escape(title) + '</div>'
            + '<div class="banner-sub">' + html.escape(text) + '</div></div></div>')


def ring_panel_html(gc_percent, percents):
    """Ring split into A, T, G, C (all valid sequences together) with the GC% in the middle."""
    stops = []
    start = 0
    for base in ["A", "T", "G", "C"]:
        end = start + percents[base]
        stops.append(NUCLEOTIDE_COLORS[base] + " " + str(round(start, 2)) + "% " + str(round(end, 2)) + "%")
        start = end
    panel = ('<div class="ring-panel"><div class="ring"><div class="ring-blob ring-blob-1"></div>'
             + '<div class="ring-blob ring-blob-2"></div><div class="ring-blob ring-blob-3"></div>'
             + '<div class="ring-data" style="background:conic-gradient(' + ",".join(stops) + ')"></div>'
             + '<div class="ring-centre"><div class="ring-label">Overall GC</div><div class="ring-value">'
             + str(gc_percent) + '%</div></div></div><div class="base-row">')
    for base in ["A", "T", "G", "C"]:
        panel += ('<div><div class="base-badge" style="background:' + NUCLEOTIDE_COLORS[base] + '">' + base
                  + '</div><div class="base-percent">' + str(percents[base]) + '%</div></div>')
    return panel + '</div></div>'


def barcode_html(sequence, limit=48):
    """The first bases as coloured stripes, like a DNA barcode.
    It is ONE element with a striped background, which is much lighter than 48 elements."""
    shown = sequence[:limit]
    if shown == "":
        return '<div class="barcode"></div>'
    stops = []
    for index in range(len(shown)):
        color = NUCLEOTIDE_COLORS.get(shown[index], "#8a7a90")          # grey = not A, T, G or C
        stops.append(color + " " + str(round(index * 100 / len(shown), 2)) + "% "
                     + str(round((index + 1) * 100 / len(shown), 2)) + "%")
    return '<div class="barcode" style="background:linear-gradient(90deg,' + ",".join(stops) + ')"></div>'


def stat_card_html(label, value, note):
    """One statistic card: small label, big number, small note."""
    return ('<div class="stat-card"><div class="stat-label">' + label + '</div>'
            + '<div class="stat-value">' + str(value) + '</div>'
            + '<div class="stat-note">' + note + '</div></div>')


def composition_bar_html(percents):
    """A thin bar split into A, T, G, C coloured parts (widths = percentages)."""
    parts = '<div class="comp-bar">'
    for base in ["A", "T", "G", "C"]:
        parts += ('<span style="width:' + str(percents[base]) + '%;background:'
                  + NUCLEOTIDE_COLORS[base] + '"></span>')
    return parts + '</div>'


def legend_html():
    """Small coloured dots explaining which colour is which base."""
    parts = '<div class="legend">'
    for base in ["A", "T", "G", "C"]:
        parts += '<i style="background:' + NUCLEOTIDE_COLORS[base] + '"></i>' + base
    return parts + '</div>'


def sequence_card_html(record, length, gc_percent, percents):
    """One swipeable card for one sequence. percents is None for invalid sequences."""
    description = record["description"]
    if description == "":
        description = "No description"
    card = ('<div class="seq-card">' + barcode_html(record["sequence"]) + '<div class="seq-id">' + html.escape(record["id"]) + '</div>'
            + '<div class="seq-desc">' + html.escape(description) + '</div>'
            + '<span class="pill">' + str(length) + ' bp</span>')
    if percents is None:
        bad = " ".join(record["bad_characters"])
        if bad == "":
            bad = "empty"
        card += '<span class="pill pill-bad">Invalid: ' + html.escape(bad) + '</span>'
    else:
        card += '<span class="pill">GC ' + str(gc_percent) + '%</span>' + composition_bar_html(percents)
    return card + '</div>'


def carousel_html(cards):
    """Put a list of card HTML strings into one horizontal, swipeable row."""
    return '<div class="carousel">' + "".join(cards) + '</div>'


def chart_slide_html(title, png_bytes):
    """One chart slide: the PNG is embedded as base64 text inside an <img> tag."""
    encoded = base64.b64encode(png_bytes).decode("ascii")
    return ('<div class="chart-slide"><img src="data:image/png;base64,' + encoded
            + '" alt="' + title + '"></div>')


def chart_card_html(title, png_bytes, narrow=False):
    """One chart in a card. narrow=True keeps the square heatmap from getting too big."""
    size_class = "chart-card"
    if narrow:
        size_class = "chart-card chart-narrow"
    encoded = base64.b64encode(png_bytes).decode("ascii")
    return ('<div class="' + size_class + '"><img src="data:image/png;base64,' + encoded
            + '" alt="' + title + '"></div>')


def highlight_motif_html(sequence, positions, motif_length):
    """Return the sequence with every base inside a motif hit highlighted."""
    covered = set()                                  # a set is much faster to search than a list
    for position in positions:
        for index in range(position - 1, position - 1 + motif_length):
            covered.add(index)
    text = ""
    for index in range(len(sequence)):
        if index in covered:
            text += '<span class="motif-hit">' + sequence[index] + '</span>'
        else:
            text += sequence[index]
    return '<div class="sequence-box">' + text + '</div>'
