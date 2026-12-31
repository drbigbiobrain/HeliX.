"""
app.py
The Streamlit user interface. NO biology logic here: this file only
calls functions from fasta_parser, analysis, charts, report, auth,
components and theme, and shows their results on screen.

Run with:  python -m streamlit run app.py
"""

from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import analysis
import auth
import charts
import components
import report
import theme
from fasta_parser import read_fasta, add_validation, get_valid_records

APP_FOLDER = Path(__file__).parent

# set_page_config must be the first Streamlit command.
# page_icon = our own DNA logo picture (shown in the browser tab instead of an emoji)
st.set_page_config(page_title="Helix · FASTA Analyzer", page_icon=str(APP_FOLDER / "assets" / "logo.png"),
                   layout="wide", initial_sidebar_state="auto")

SAMPLE_FILE = APP_FOLDER / "sample_data" / "sample.fasta"
FASTA_TYPES = ["fasta", "fa", "fna", "txt"]
PAGES = ["Overview", "Composition", "GC & AT", "Tools", "Motifs", "Compare", "Charts", "Export"]
PAGE_ICONS = {"Overview": ":material/dashboard:", "Composition": ":material/donut_small:",
              "GC & AT": ":material/percent:", "Tools": ":material/biotech:",
              "Motifs": ":material/search:", "Compare": ":material/compare_arrows:",
              "Charts": ":material/bar_chart:", "Export": ":material/download:"}
EXPORT_FORMATS = ["Text report (TXT)", "Full report with charts (PDF)", "Data table (CSV)", "Everything (ZIP)"]
# The login page helix and ribbon are drawn from this short piece of DNA
SHOWCASE_DNA = "ATGGTGCATCTGACTCCTGAGGAGAAGTCTGCCGTTACTGCCCTG"
MOTIF_PRESETS = ["GAATTC", "TATAAA", "ATG", "TATA"]
NO_VALID_MESSAGE = "There are no valid sequences to analyse. See the notes on the Overview page."


# =================================================================
# 1. SESSION STATE (Streamlit's memory between clicks)
# =================================================================
def init_state():
    """Create the session-state keys the first time the app runs."""
    defaults = {"logged_in": False, "username": "", "dark_mode": True, "records": [],
                "file_name": "", "upload_key": "", "error": "", "toast": "",
                "motif": "GAATTC", "sequence_index": 0, "page": "Overview",
                "compare_selection": [0, 1]}
    for key in defaults:
        if key not in st.session_state:
            st.session_state[key] = defaults[key]


def count_text(number, word):
    """Return '1 sequence' or '5 sequences' (correct plural)."""
    if number == 1:
        return "1 " + word
    return str(number) + " " + word + "s"


def save_records(records, file_name, problems):
    """Validate the sequences and remember them in session state."""
    add_validation(records)
    st.session_state["records"] = records
    st.session_state["file_name"] = file_name
    st.session_state["error"] = " ".join(problems)
    st.session_state["sequence_index"] = 0
    st.session_state["compare_selection"] = [0, 1]          # first two sequences
    if len(records) > 0:
        st.session_state["toast"] = "Loaded " + count_text(len(records), "sequence") + " from " + file_name


def load_uploaded_files(uploaded_files):
    """Read every uploaded file and put all their sequences into ONE list."""
    all_records = []
    file_names = []
    problems = []
    for uploaded_file in uploaded_files:
        text = uploaded_file.getvalue().decode("utf-8-sig", errors="replace")
        try:
            all_records += read_fasta(text)
            file_names.append(uploaded_file.name)
        except ValueError as error:
            problems.append(uploaded_file.name + ": " + str(error))
    save_records(all_records, ", ".join(file_names), problems)


def load_sample():
    """Load the sample FASTA file that ships with the project."""
    records = read_fasta(SAMPLE_FILE.read_text(encoding="utf-8"))
    save_records(records, SAMPLE_FILE.name, [])


def handle_upload(uploaded_files):
    """Load the uploaded files once. Returns True if NEW files were loaded."""
    if uploaded_files is None or len(uploaded_files) == 0:
        return False
    upload_key = ""
    for uploaded_file in uploaded_files:
        upload_key += uploaded_file.name + str(uploaded_file.size) + ";"
    if upload_key == st.session_state["upload_key"]:
        return False                                  # same files as before: do nothing
    st.session_state["upload_key"] = upload_key
    load_uploaded_files(uploaded_files)
    return True


def show_pending_messages():
    """Show a small pop-up (toast) after loading, or an error box if loading failed."""
    if st.session_state["toast"] != "":
        st.toast(st.session_state["toast"], icon=":material/check_circle:")
        st.session_state["toast"] = ""
    if st.session_state["error"] != "":
        st.error(st.session_state["error"])


def make_labels(records):
    """Make unique labels like '1. SEQ001' for select boxes."""
    labels = []
    for number, record in enumerate(records, start=1):
        labels.append(str(number) + ". " + record["id"])
    return labels


def show_table(table, index_column):
    """Show a pandas table with one column as the row labels.
    astype(str) keeps numbers exactly as calculated (27.73, not 27.7300)."""
    st.table(table.set_index(index_column).astype(str))


def show_html(snippet):
    """Show an HTML snippet built in components.py."""
    st.markdown(snippet, unsafe_allow_html=True)


# =================================================================
# 2. LOGIN AND LOGOUT
# =================================================================
def log_in(username):
    """Remember that the user is signed in."""
    st.session_state["logged_in"] = True
    st.session_state["username"] = username.strip().lower()
    st.session_state["toast"] = "Welcome, " + username.strip().capitalize()


def log_out():
    """Forget the user and the loaded file, then go back to the login page."""
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["records"] = []
    st.session_state["file_name"] = ""
    st.session_state["upload_key"] = ""
    st.session_state["error"] = ""
    st.session_state["page"] = "Overview"
    st.rerun()


def save_dark_mode(widget_key):
    """Called when the switch is clicked. It runs BEFORE the page is drawn again,
    so the CSS at the top of the page already has the new colours."""
    st.session_state["dark_mode"] = st.session_state[widget_key]


def dark_mode_toggle(widget_key):
    """A Dark mode switch. The choice is kept in session_state['dark_mode']."""
    st.session_state[widget_key] = st.session_state["dark_mode"]
    st.toggle("Dark mode", key=widget_key, on_change=save_dark_mode, args=(widget_key,))


def render_sign_in_form():
    """The 'Sign in' form."""
    with st.form("sign_in_form"):
        st.markdown("### Welcome back")
        st.caption("Sign in to continue to your workspace.")
        username = st.text_input("Username", placeholder="demo")
        password = st.text_input("Password", type="password", placeholder="Your password")
        submitted = st.form_submit_button("Sign in", type="primary", icon=":material/login:")
    st.caption("Demo account: username **demo**, password **dna123**")
    if submitted:
        if auth.check_login(username, password):
            log_in(username)
            st.rerun()
        else:
            st.error("Wrong username or password. Please try again.")


def render_register_form():
    """The 'Create account' form."""
    with st.form("register_form"):
        st.markdown("### Create an account")
        st.caption("It only takes a few seconds.")
        username = st.text_input("Choose a username")
        password = st.text_input("Choose a password", type="password")
        confirm = st.text_input("Repeat the password", type="password")
        submitted = st.form_submit_button("Create account", type="primary", icon=":material/person_add:")
    if submitted:
        success, message = auth.register_user(username, password, confirm)
        if success:
            st.success(message)
        else:
            st.error(message)


def showcase_codons():
    """Return [(codon, amino acid letter), ...] for the ribbon on the login page."""
    protein = analysis.translate(SHOWCASE_DNA)[0]
    codons = []
    for number in range(len(protein)):
        codons.append((SHOWCASE_DNA[number * 3:number * 3 + 3], protein[number]))
    return codons


def render_login_page():
    """Login page: hero with the DNA animation on the left, forms on the right."""
    show_html(theme.LOGIN_PAGE_CSS)                   # no sidebar on this page
    show_html(components.dna_air_html())              # faint letters floating behind everything
    brand_column, toggle_column = st.columns([5, 1], vertical_alignment="center")
    brand_column.markdown(components.brand_html(), unsafe_allow_html=True)
    with toggle_column:
        dark_mode_toggle("login_dark_mode")
    hero_column, form_column = st.columns([1.25, 1], gap="large", vertical_alignment="center")
    hero_column.markdown(components.login_hero_html(SHOWCASE_DNA[:24], showcase_codons()), unsafe_allow_html=True)
    with form_column:
        sign_in_tab, register_tab = st.tabs(["Sign in", "Create account"])
        with sign_in_tab:
            render_sign_in_form()
        with register_tab:
            render_register_form()
    show_pending_messages()


# =================================================================
# 3. SIDEBAR AND TOP BAR
# =================================================================
def render_sidebar(records):
    """Sidebar from top to bottom: logo, pages, data. Returns the empty place for the export section,
    which is filled at the very end so that it never delays the page itself."""
    with st.sidebar:
        show_html(components.brand_html())
        if len(records) > 0:
            render_navigation()
        show_html('<div class="eyebrow">Your data</div>')
        new_files = handle_upload(st.file_uploader("Upload FASTA files", type=FASTA_TYPES, key="sidebar_upload",
                                                   accept_multiple_files=True, label_visibility="collapsed",
                                                   help="Hold Ctrl to pick several files at once"))
        st.button("Use sample file", key="sidebar_sample", icon=":material/science:", on_click=load_sample)
        export_place = st.container()
    if new_files:
        st.rerun()                                    # draw again, now with the new sequences
    return export_place


def report_files(records, valid_records):
    """Build the text report and the CSV table. Returns (text, csv)."""
    file_name = st.session_state["file_name"]
    motif = st.session_state["motif"]
    return (report.build_text_report(records, valid_records, file_name, motif),
            report.build_csv(records, file_name, motif))


def build_export(export_format, records, valid_records):
    """Build ONE export file. Returns (contents, file name, file type)."""
    text_report, csv_text = report_files(records, valid_records)
    if export_format == EXPORT_FORMATS[0]:
        return text_report, "fasta_report.txt", "text/plain"
    if export_format == EXPORT_FORMATS[1]:
        pdf_bytes = pdf_report(records, valid_records, st.session_state["file_name"], st.session_state["motif"])
        return pdf_bytes, "fasta_report.pdf", "application/pdf"
    if export_format == EXPORT_FORMATS[2]:
        return csv_text, "fasta_results.csv", "text/csv"
    files = [("fasta_report.txt", text_report), ("fasta_results.csv", csv_text),
             ("fasta_report.pdf", pdf_report(records, valid_records, st.session_state["file_name"],
                                             st.session_state["motif"]))]
    for title, file_name, png_bytes in build_all_charts(valid_records, False):
        files.append(("charts/" + file_name, png_bytes))
    return report.build_zip(files), "helix_export.zip", "application/zip"


@st.fragment
def render_sidebar_export(records, valid_records):
    """'Export report' in the sidebar: choose a format, then download, from any page.
    Only the chosen format is built, so the slower PDF and ZIP cost nothing until you ask for them."""
    show_html('<div class="eyebrow">Export report</div>')
    export_format = st.selectbox("Format", EXPORT_FORMATS, key="export_format", label_visibility="collapsed")
    contents, file_name, file_type = build_export(export_format, records, valid_records)
    st.download_button("Export report", contents, file_name, file_type, key="sidebar_export",
                       type="primary", icon=":material/download:")


def time_greeting():
    """Return 'Good morning', 'Good afternoon' or 'Good evening'."""
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    if hour < 18:
        return "Good afternoon"
    return "Good evening"


def render_top_bar(records):
    """Greeting on the left; account menu (dark mode + log out) on the right."""
    subtitle = "No file loaded yet. Add a FASTA file to begin."
    if len(records) > 0:
        valid_count = len(get_valid_records(records))
        subtitle = (st.session_state["file_name"] + "  ·  " + count_text(len(records), "sequence")
                    + "  ·  " + str(valid_count) + " valid")
    greeting_column, account_column = st.columns([5, 1.3], vertical_alignment="center")
    greeting_column.markdown(components.greeting_html(time_greeting(), st.session_state["username"], subtitle),
                             unsafe_allow_html=True)
    with account_column:
        with st.popover(":material/account_circle: " + st.session_state["username"].capitalize()):
            show_html(components.user_chip_html(st.session_state["username"]))
            dark_mode_toggle("account_dark_mode")
            if st.button("Log out", key="popover_logout", icon=":material/logout:"):
                log_out()


def render_empty_state():
    """Home page after login, when no file is loaded yet."""
    show_html(components.dna_air_html())
    helix_column, text_column = st.columns([1, 1.2], gap="large", vertical_alignment="center")
    helix_column.markdown(components.dna_helix_html(SHOWCASE_DNA[:24]), unsafe_allow_html=True)
    with text_column:
        show_html(components.page_header_html("Start with a FASTA file", "Upload one or more DNA FASTA files, or try "
                                              "the sample file to see every feature in action."))
        if handle_upload(st.file_uploader("Upload FASTA files", type=FASTA_TYPES, key="main_upload",
                                          accept_multiple_files=True, label_visibility="collapsed")):
            st.rerun()
        st.button("Use the sample file", key="main_sample", type="primary", icon=":material/science:",
                  on_click=load_sample)
    show_html(components.codon_ribbon_html(showcase_codons()))
    show_html(components.feature_grid_html([
        ("Composition and GC", "Counts and percentages of A, T, G and C for every sequence."),
        ("Sequence tools", "Complement, RNA, protein, start and stop codons, reading frames."),
        ("Motifs and comparison", "Find a pattern, or compare sequences base by base."),
        ("Charts and reports", "Export everything as PDF, TXT, CSV or PNG.")]))


def go_to_page(page_name):
    """Called when a navigation button is clicked: remember the new page."""
    st.session_state["page"] = page_name


def go_to_phone_page():
    """Called when the page menu for phones is used."""
    st.session_state["page"] = st.session_state["phone_page"]


def render_navigation():
    """One button per page, in the sidebar. The current page is the coloured (primary) one."""
    with st.container(key="nav"):
        for page_name in PAGES:
            button_type = "secondary"
            if page_name == st.session_state["page"]:
                button_type = "primary"
            st.button(page_name, key="nav_" + str(PAGES.index(page_name)), type=button_type,
                      icon=PAGE_ICONS[page_name], on_click=go_to_page, args=(page_name,))


def render_phone_navigation():
    """The same pages as a drop-down. The CSS shows it on small screens only."""
    with st.container(key="phone_nav"):
        st.session_state["phone_page"] = st.session_state["page"]
        st.selectbox("Page", PAGES, key="phone_page", on_change=go_to_phone_page)


# =================================================================
# 4. OVERVIEW PAGE
# =================================================================
def page_overview(records, valid_records):
    """Banner and spotlight buttons, statistic cards, sequence cards, and the composition ring."""
    if len(valid_records) == 0:
        st.warning("There are no valid sequences to analyse. The notes below explain why.")
        show_sequence_cards(records)
        show_validation_notes(records)
        return
    banner_column, spotlight_column = st.columns([2.15, 1], gap="medium")
    with banner_column:
        show_banner(records, valid_records)
    with spotlight_column:
        show_spotlight(records, valid_records)
    main_column, ring_column = st.columns([2.15, 1], gap="medium")
    with main_column:
        show_statistics(valid_records)
        show_sequence_cards(records)
    with ring_column:
        all_bases = "".join([record["sequence"] for record in valid_records])
        counts, percents = analysis.nucleotide_composition(all_bases)
        show_html(components.ring_panel_html(analysis.gc_at_content(all_bases)[0], percents))
    show_validation_notes(records)


def show_banner(records, valid_records):
    """The big banner. Its helix uses the first bases of the first valid sequence."""
    first = valid_records[0]
    excluded = len(records) - len(valid_records)
    text = (count_text(len(records), "sequence") + ", " + str(len(valid_records)) + " valid and "
            + str(excluded) + " excluded. The helix shows the first bases of " + first["id"] + ".")
    show_html(components.banner_html(st.session_state["file_name"], text, "Current file", first["sequence"][:30]))


def open_in_tools(index):
    """Called when a spotlight button is clicked: open that sequence on the Tools page."""
    st.session_state["sequence_index"] = index
    st.session_state["page"] = "Tools"


def show_spotlight(records, valid_records):
    """Three buttons: the longest, the most GC-rich and the most AT-rich sequence."""
    longest = valid_records[0]
    highest = valid_records[0]
    lowest = valid_records[0]
    for record in valid_records:
        gc_percent = analysis.gc_at_content(record["sequence"])[0]
        if len(record["sequence"]) > len(longest["sequence"]):
            longest = record
        if gc_percent > analysis.gc_at_content(highest["sequence"])[0]:
            highest = record
        if gc_percent < analysis.gc_at_content(lowest["sequence"])[0]:
            lowest = record
    rows = [("Longest", longest, str(len(longest["sequence"])) + " bp", ":material/straighten:"),
            ("Highest GC", highest, str(analysis.gc_at_content(highest["sequence"])[0]) + "%", ":material/trending_up:"),
            ("Lowest GC", lowest, str(analysis.gc_at_content(lowest["sequence"])[0]) + "%", ":material/trending_down:")]
    for number in range(3):
        label, record, value, icon = rows[number]
        st.button(label + ": **" + record["id"] + "** · " + value, key="spot_" + str(number), icon=icon,
                  on_click=open_in_tools, args=(records.index(record),))


def show_statistics(valid_records):
    """Three statistic cards (valid sequences only)."""
    lengths = []
    gc_values = []
    for record in valid_records:
        lengths.append(analysis.sequence_length(record["sequence"]))
        gc_values.append(analysis.gc_at_content(record["sequence"])[0])
    cards = [("Total bases", sum(lengths), "valid sequences only"),
             ("Average length", str(analysis.average(lengths)) + " bp", "per valid sequence"),
             ("Average GC", str(analysis.average(gc_values)) + "%", "mean of the valid sequences")]
    show_stat_cards(cards)


def show_stat_cards(cards):
    """Show a list of (label, value, note) as cards side by side."""
    columns = st.columns(len(cards))
    for number in range(len(cards)):
        label, value, note = cards[number]
        columns[number].markdown(components.stat_card_html(label, value, note), unsafe_allow_html=True)


def show_sequence_cards(records):
    """The swipeable row with one card per sequence."""
    show_html(components.section_title_html("Sequences", "swipe or scroll sideways"))
    sequence_cards = []
    for record in records:
        sequence_cards.append(sequence_card(record))
    show_html(components.carousel_html(sequence_cards) + components.legend_html())


def sequence_card(record):
    """Work out the numbers for one sequence and build its card."""
    length = analysis.sequence_length(record["sequence"])
    if not record["is_valid"]:
        return components.sequence_card_html(record, length, 0, None)
    counts, percents = analysis.nucleotide_composition(record["sequence"])
    gc_percent, at_percent = analysis.gc_at_content(record["sequence"])
    return components.sequence_card_html(record, length, gc_percent, percents)


def show_validation_notes(records):
    """A warning for every invalid sequence."""
    for record in records:
        if record["is_valid"]:
            continue
        if len(record["bad_characters"]) == 0:
            st.warning(record["id"] + " is empty, so it is excluded from all calculations.")
        else:
            st.warning(record["id"] + " contains characters that are not A, T, G or C ("
                       + ", ".join(record["bad_characters"]) + "), so it is excluded from all calculations.")


# =================================================================
# 5. COMPOSITION AND GC & AT PAGES
# =================================================================
def get_names_and_percents(valid_records):
    """Collect sequence IDs and their composition percentages for the charts."""
    names = []
    percents_list = []
    for record in valid_records:
        names.append(record["id"])
        percents_list.append(analysis.nucleotide_composition(record["sequence"])[1])
    return names, percents_list


def get_gc_at_lists(valid_records):
    """Return three lists: names, GC% values and AT% values."""
    names = []
    gc_values = []
    at_values = []
    for record in valid_records:
        gc_percent, at_percent = analysis.gc_at_content(record["sequence"])
        names.append(record["id"])
        gc_values.append(gc_percent)
        at_values.append(at_percent)
    return names, gc_values, at_values


def page_composition(valid_records, dark_mode):
    """The grouped bar chart, plus a table of A/T/G/C counts and percentages."""
    show_html(components.page_header_html("Nucleotide composition", "How much A, T, G and C each sequence contains."))
    show_chart("Nucleotide composition", valid_records, dark_mode)
    table = report.build_summary_table(valid_records, st.session_state["file_name"], st.session_state["motif"])
    columns = ["ID", "Length", "A count", "T count", "G count", "C count", "A %", "T %", "G %", "C %"]
    show_table(table[columns], "ID")


def page_gc_at(valid_records, dark_mode):
    """GC% and AT% table plus two comparison charts."""
    show_html(components.page_header_html("GC and AT content", "G–C pairs are held by 3 hydrogen bonds and A–T pairs "
                                          "by 2, so GC-rich DNA is more stable and melts at a higher temperature."))
    left_column, right_column = st.columns(2)
    with left_column:
        show_chart("GC content", valid_records, dark_mode)
    with right_column:
        show_chart("AT content", valid_records, dark_mode)
    names, gc_values, at_values = get_gc_at_lists(valid_records)
    rows = []
    for number in range(len(names)):
        rows.append({"ID": names[number], "GC %": gc_values[number], "AT %": at_values[number]})
    show_table(pd.DataFrame(rows), "ID")


# =================================================================
# 6. SEQUENCE TOOLS PAGE
# =================================================================
def step_sequence(step, total):
    """Called by Previous (-1) and Next (+1). The % makes it wrap around at the ends."""
    st.session_state["sequence_index"] = (st.session_state["sequence_index"] + step) % total


def pick_sequence():
    """Called when another sequence is chosen in the select box."""
    st.session_state["sequence_index"] = st.session_state["sequence_box"]


def choose_sequence(records):
    """Select box plus Previous / Next buttons. Returns the chosen record."""
    labels = make_labels(records)
    st.session_state["sequence_box"] = st.session_state["sequence_index"]
    select_column, previous_column, next_column = st.columns([4, 1, 1], vertical_alignment="bottom")
    select_column.selectbox("Sequence", range(len(records)), format_func=labels.__getitem__,
                            key="sequence_box", on_change=pick_sequence)
    previous_column.button("Previous", key="previous_sequence", icon=":material/chevron_left:",
                           on_click=step_sequence, args=(-1, len(records)))
    next_column.button("Next", key="next_sequence", icon=":material/chevron_right:",
                       on_click=step_sequence, args=(1, len(records)))
    return records[st.session_state["sequence_index"]]


@st.fragment                 # clicks inside this page redraw only this page, not the whole app
def page_sequence_tools(records):
    """Complement, reverse complement, RNA, protein and codons for one sequence."""
    show_html(components.page_header_html("Sequence tools", "Complement, RNA, protein and codons for one sequence."))
    record = choose_sequence(records)
    if record["sequence"] == "":
        st.warning(record["id"] + " is empty. Choose another sequence.")
        return
    if not record["is_valid"]:
        st.warning(record["id"] + " is invalid (not A, T, G, C: " + ", ".join(record["bad_characters"])
                   + "). Choose another sequence.")
        return
    sequence = record["sequence"]
    st.caption("Original DNA, 5' → 3' · " + str(len(sequence)) + " bp")
    st.code(sequence, language=None, wrap_lines=True)
    tabs = st.tabs(["Complement", "Reverse complement", "RNA", "Protein", "Start & stop codons"])
    tabs[0].code(analysis.complement(sequence), language=None, wrap_lines=True)
    tabs[1].code(analysis.reverse_complement(sequence), language=None, wrap_lines=True)
    tabs[2].code(analysis.transcribe(sequence), language=None, wrap_lines=True)
    with tabs[3]:
        show_translation(sequence)
    with tabs[4]:
        show_codons(sequence)


def show_translation(sequence):
    """Show the protein (frame 1) and a note about leftover bases."""
    protein, leftover_bases = analysis.translate(sequence)
    st.caption("Reading frame 1 · * marks a stop codon")
    st.code(protein, language=None, wrap_lines=True)
    if leftover_bases > 0:
        st.info("The length (" + str(len(sequence)) + ") is not a multiple of 3, so the last "
                + str(leftover_bases) + " base(s) were not translated.", icon=":material/info:")


def positions_text(positions):
    """Turn [1, 31] into '1, 31', or 'None found' for an empty list."""
    if len(positions) == 0:
        return "None found"
    text_list = []
    for position in positions:
        text_list.append(str(position))
    return ", ".join(text_list)


def show_codons(sequence):
    """Show start/stop codon positions and the simple ORF."""
    start_positions, stop_positions = analysis.find_start_stop_codons(sequence)
    left_column, right_column = st.columns(2)
    left_column.markdown(components.stat_card_html("Start codons (ATG) · frame 1",
                         len(start_positions), "at " + positions_text(start_positions)), unsafe_allow_html=True)
    right_column.markdown(components.stat_card_html("Stop codons (TAA, TAG, TGA) · frame 1",
                          len(stop_positions), "at " + positions_text(stop_positions)), unsafe_allow_html=True)
    orf = analysis.find_orf(sequence)
    if orf is None:
        st.info("No open reading frame found (no ATG followed by an in-frame stop codon).")
    else:
        st.success("Open reading frame from base " + str(orf["start"]) + " to " + str(orf["end"])
                   + " (" + str(len(orf["orf"])) + " bp). Protein: " + orf["protein"])


# =================================================================
# 7. MOTIF SEARCH PAGE
# =================================================================
def set_motif(motif):
    """Called when a quick-pick button is clicked: put that motif in the text box."""
    st.session_state["motif_input"] = motif


def motif_input():
    """Motif text box plus quick-pick buttons. Returns the motif typed by the user."""
    if "motif_input" not in st.session_state:
        st.session_state["motif_input"] = st.session_state["motif"]
    motif = st.text_input("Motif (A, T, G, C only)", key="motif_input", placeholder="e.g. GAATTC")
    st.caption("Quick picks")
    preset_columns = st.columns(len(MOTIF_PRESETS) + 2)       # extra empty columns keep buttons small
    for number in range(len(MOTIF_PRESETS)):
        preset = MOTIF_PRESETS[number]
        preset_columns[number].button(preset, key="preset_" + preset, on_click=set_motif, args=(preset,))
    st.session_state["motif"] = motif                  # remembered for the Export page
    return motif


def page_motif_search(valid_records):
    """Find the motif in every valid sequence and highlight the hits."""
    show_html(components.page_header_html("Motif search", "Find a short pattern in every valid sequence. "
                                          "Overlapping matches are counted too."))
    motif = motif_input()
    results = []
    try:
        for record in valid_records:
            results.append(analysis.find_motif(record["sequence"], motif))
    except ValueError as error:
        st.warning(str(error))
        return
    rows = []
    total_hits = 0
    for number in range(len(valid_records)):
        total_hits += len(results[number])
        rows.append({"ID": valid_records[number]["id"], "Hits": len(results[number]),
                     "Positions (1-based)": positions_text(results[number])})
    show_html(components.stat_card_html("Total hits for " + motif.strip().upper(), total_hits,
                                        "overlapping matches included"))
    show_table(pd.DataFrame(rows), "ID")
    labels = make_labels(valid_records)
    choice = st.selectbox("Highlight hits in", labels)
    chosen = labels.index(choice)
    show_html(components.highlight_motif_html(valid_records[chosen]["sequence"], results[chosen],
                                              len(motif.strip())))


# =================================================================
# 8. COMPARE PAGE
# =================================================================
def toggle_compare(index):
    """Called when a sequence button is clicked: select it, or unselect it if already selected."""
    selection = st.session_state["compare_selection"]
    if index in selection:
        selection.remove(index)
    else:
        selection.append(index)


def choose_compare_sequences(valid_records):
    """One button per sequence. Selected ones are coloured. Returns the chosen records."""
    st.caption("Tap sequences to select or unselect them")
    selection = st.session_state["compare_selection"]
    columns = st.columns(4)
    for index in range(len(valid_records)):
        button_type = "secondary"
        icon = ":material/add:"
        if index in selection:
            button_type = "primary"
            icon = ":material/check:"
        columns[index % 4].button(valid_records[index]["id"], key="compare_" + str(index), type=button_type,
                                  icon=icon, on_click=toggle_compare, args=(index,))
    chosen_records = []
    for index in sorted(selection):
        if index < len(valid_records):
            chosen_records.append(valid_records[index])
    return chosen_records


@st.fragment                 # clicks inside this page redraw only this page, not the whole app
def page_compare(valid_records, dark_mode):
    """Pick 2+ sequences; see identity, differences and a heatmap."""
    show_html(components.page_header_html("Compare sequences", "A simple position-by-position comparison (base 1 vs "
                                          "base 1, base 2 vs base 2 …). This is NOT a full alignment: no gaps are inserted."))
    if len(valid_records) < 2:
        st.info("Comparing needs at least 2 valid sequences, but your data has "
                + count_text(len(valid_records), "valid sequence") + ". Upload a FASTA file with several "
                "sequences, or select several files at once in the uploader (hold Ctrl while clicking).",
                icon=":material/info:")
        return
    chosen_records = choose_compare_sequences(valid_records)
    if len(chosen_records) < 2:
        st.warning("Please select at least 2 sequences to compare.")
        return
    if len(chosen_records) == 2:
        show_pair_cards(chosen_records[0], chosen_records[1])
        show_match_line(chosen_records[0], chosen_records[1])
    else:
        show_pair_table(chosen_records)
        show_heatmap(chosen_records, dark_mode)


def show_pair_cards(record_a, record_b):
    """Four statistic cards for one pair of sequences."""
    result = analysis.compare_sequences(record_a["sequence"], record_b["sequence"])
    cards = [("Identity", str(result["identity_percent"]) + "%", "over " + str(result["compared_length"]) + " bases"),
             ("Matching bases", result["matches"], "same base, same position"),
             ("Length difference", str(result["length_difference"]) + " bp", "between the two"),
             ("GC difference", str(result["gc_difference"]) + "%", "between the two")]
    show_stat_cards(cards)


def show_pair_table(chosen_records):
    """Table with one row for every pair of chosen sequences."""
    rows = []
    for first in range(len(chosen_records)):
        for second in range(first + 1, len(chosen_records)):
            record_a = chosen_records[first]
            record_b = chosen_records[second]
            result = analysis.compare_sequences(record_a["sequence"], record_b["sequence"])
            rows.append({"Pair": record_a["id"] + " vs " + record_b["id"],
                         "Identity %": result["identity_percent"], "Matches": result["matches"],
                         "Length diff": result["length_difference"], "GC diff": result["gc_difference"]})
    show_table(pd.DataFrame(rows), "Pair")


def show_match_line(record_a, record_b):
    """Show the two sequences on top of each other with | for matches."""
    line = analysis.match_line(record_a["sequence"], record_b["sequence"])
    text = ""
    for start in range(0, len(line), 60):
        text += record_a["id"].ljust(8) + " " + record_a["sequence"][start:start + 60] + "\n"
        text += " " * 9 + line[start:start + 60] + "\n"
        text += record_b["id"].ljust(8) + " " + record_b["sequence"][start:start + 60] + "\n\n"
    st.caption("Match view:  |  = same base,  .  = different base")
    st.code(text, language=None)


def show_heatmap(records, dark_mode):
    """Show the pairwise identity heatmap and offer it as PNG."""
    show_chart("Pairwise identity", records, dark_mode)
    st.download_button("Download heatmap (PNG)", chart_png("Pairwise identity", records, dark_mode),
                       "identity_heatmap.png", "image/png", key="compare_heatmap_png", icon=":material/download:")


# =================================================================
# 9. CHARTS AND EXPORT PAGES
# =================================================================
# Every chart: its title and its PNG file name
CHART_FILES = {"Nucleotide composition": "composition_chart.png", "GC content": "gc_content_chart.png",
               "AT content": "at_content_chart.png", "Length distribution": "length_chart.png",
               "Pairwise identity": "identity_heatmap.png"}


def chart_titles(valid_records):
    """The charts that can be drawn (the heatmap needs at least 2 sequences)."""
    titles = list(CHART_FILES)
    if len(valid_records) < 2:
        titles.remove("Pairwise identity")
    return titles


def draw_chart(title, valid_records, dark_mode):
    """Draw one matplotlib chart and return the figure."""
    palette = theme.get_palette(dark_mode)
    names, gc_values, at_values = get_gc_at_lists(valid_records)
    if title == "Nucleotide composition":
        return charts.nucleotide_composition_chart(names, get_names_and_percents(valid_records)[1], palette)
    if title == "GC content":
        return charts.gc_content_chart(names, gc_values, palette)
    if title == "AT content":
        return charts.at_content_chart(names, at_values, palette)
    sequences = []
    lengths = []
    for record in valid_records:
        sequences.append(record["sequence"])
        lengths.append(analysis.sequence_length(record["sequence"]))
    if title == "Length distribution":
        return charts.length_distribution_chart(names, lengths, palette)
    return charts.identity_heatmap(names, analysis.pairwise_identity_matrix(sequences), palette)


# st.cache_data = Streamlit remembers the result. Drawing a chart is the slowest thing in the app,
# so each one is drawn once per data set and colour mode, and after that it is reused.
@st.cache_data(show_spinner=False, max_entries=60)
def chart_png(title, valid_records, dark_mode):
    """Return one chart as PNG bytes."""
    figure = draw_chart(title, valid_records, dark_mode)
    png_bytes = charts.figure_to_png(figure)
    plt.close(figure)
    return png_bytes


# ttl=600: a remembered PDF is used for at most 10 minutes, so the time printed in it stays about right.
@st.cache_data(show_spinner="Building the PDF…", max_entries=10, ttl=600)
def pdf_report(records, valid_records, file_name, motif):
    """Return the PDF report. It always uses the light colours, which print better."""
    text_report = report.build_text_report(records, valid_records, file_name, motif)
    figures = []
    if len(valid_records) > 0:
        for title in chart_titles(valid_records):
            figures.append(draw_chart(title, valid_records, False))
    return charts.build_pdf_report(text_report, figures)


def show_chart(title, valid_records, dark_mode):
    """Show one chart in a card."""
    show_html(components.chart_card_html(title, chart_png(title, valid_records, dark_mode),
                                         narrow=(title == "Pairwise identity")))


def build_all_charts(valid_records, dark_mode):
    """Return every chart as a list of (title, file name, png bytes)."""
    results = []
    if len(valid_records) > 0:
        for title in chart_titles(valid_records):
            results.append((title, CHART_FILES[title], chart_png(title, valid_records, dark_mode)))
    return results


def chart_download_buttons(all_charts, key_prefix):
    """One small download button per chart, side by side."""
    columns = st.columns(3)                            # 3 per row, so the names fit
    for number in range(len(all_charts)):
        title, file_name, png_bytes = all_charts[number]
        columns[number % 3].download_button(title, png_bytes, file_name, "image/png",
                                        key=key_prefix + file_name, icon=":material/image:")


@st.fragment                 # clicks inside this page redraw only this page, not the whole app
def page_charts(valid_records, dark_mode):
    """All charts in a swipeable carousel, plus PNG downloads."""
    show_html(components.page_header_html("Charts", "Swipe or scroll sideways to see every chart."))
    all_charts = build_all_charts(valid_records, dark_mode)
    slides = []
    for title, file_name, png_bytes in all_charts:
        slides.append(components.chart_slide_html(title, png_bytes))
    show_html(components.carousel_html(slides))
    st.caption("Download a chart as PNG")
    chart_download_buttons(all_charts, "charts_")


@st.fragment                 # clicks inside this page redraw only this page, not the whole app
def page_export(records, valid_records, dark_mode):
    """Preview the report and download every file separately."""
    motif = st.session_state["motif"].strip().upper()
    show_html(components.page_header_html("Export", "Download each file here. The same report is also in the sidebar, "
                                          "on every page."))
    st.caption("The motif used in the export is " + motif + " (change it on the Motifs page).")
    notes = ["Six sections of text", "Report and charts", "Opens in Excel", "All files together"]
    icons = [":material/description:", ":material/picture_as_pdf:", ":material/table_view:", ":material/folder_zip:"]
    columns = st.columns(4)
    for number in range(4):
        contents, file_name, file_type = build_export(EXPORT_FORMATS[number], records, valid_records)
        with columns[number]:
            show_html(components.stat_card_html(notes[number], file_name.split(".")[-1].upper(), file_name))
            st.download_button("Download", contents, file_name, file_type, key="export_" + str(number),
                               type="primary", icon=icons[number])
    show_html(components.section_title_html("Chart images", "PNG"))
    chart_download_buttons(build_all_charts(valid_records, dark_mode), "export_")
    show_html(components.section_title_html("Preview", "text report"))
    with st.container(height=420):
        st.code(report_files(records, valid_records)[0], language=None)


# =================================================================
# 10. MAIN: runs from top to bottom on every click
# =================================================================
def render_page(page, records, valid_records):
    """Draw the chosen page."""
    dark_mode = st.session_state["dark_mode"]
    if page == "Overview":
        page_overview(records, valid_records)
    elif page == "Tools":
        page_sequence_tools(records)
    elif len(valid_records) == 0:
        st.warning(NO_VALID_MESSAGE)
    elif page == "Composition":
        page_composition(valid_records, dark_mode)
    elif page == "GC & AT":
        page_gc_at(valid_records, dark_mode)
    elif page == "Motifs":
        page_motif_search(valid_records)
    elif page == "Compare":
        page_compare(valid_records, dark_mode)
    elif page == "Charts":
        page_charts(valid_records, dark_mode)
    else:
        page_export(records, valid_records, dark_mode)


def render_dashboard():
    """Everything the user sees after signing in."""
    records = st.session_state["records"]
    export_place = render_sidebar(records)
    render_top_bar(records)
    show_pending_messages()
    if len(records) == 0:
        render_empty_state()
        return
    valid_records = get_valid_records(records)
    render_phone_navigation()
    page = st.session_state["page"]
    with st.container(key="page_" + str(PAGES.index(page))):       # the key starts the page animation
        render_page(page, records, valid_records)
    with export_place:
        render_sidebar_export(records, valid_records)


def main():
    """Apply the colours FIRST (so nothing flashes unstyled), then show the login page or the dashboard."""
    init_state()
    show_html(theme.FONT_CSS)
    show_html(theme.build_css(theme.get_palette(st.session_state["dark_mode"])))
    if st.session_state["logged_in"]:
        render_dashboard()
    else:
        render_login_page()


main()
