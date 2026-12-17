# =============================================================================
#  PUBLICATIONS — one block per paper. The newest paper goes FIRST.
#
#  To add a paper: copy one block from  dict(  to  ),  paste it at the top
#  of the list, and change the values. Leave a value as "" if you don't have it.
#
#  Each paper gets its own page on the site (good for Google Scholar),
#  and appears automatically on the Publications page and in "Latest news".
#
#  type:     "article", "preprint" or "chapter"
#  authors:  "Family name, Initials" — your own name is put in bold automatically
#  date:     "YYYY-MM-DD" if you know it, otherwise "YYYY"
#  pdf:      if you are allowed to share the PDF, put it in assets/papers/
#            and write e.g. "assets/papers/2026-mitogenomes.pdf"
#  summary_en:  2–3 plain-language sentences (optional, but very good for search engines)
# =============================================================================

PUBLICATIONS = [

        dict(
        slug="2025-asexual-lineages-coexistence",
        type="article",
        title="Long-lasting coexistence of multiple asexual lineages alongside their sexual counterparts "
              "in a fungal plant pathogen",
        authors=["Abdalrahem, A.", "Andrieux, A.", "Becheler, R.", "Duplessis, S.", "Frey, P.",
                 "Marçais, B.", "Schiffer-Forsyth, K.", "Stoeckel, S.", "Halkett, F."],
        date="2026-12-15",
        venue="Peer Community Journal",
        volume="6",
        pages="e144",
        doi="10.24072/pcjournal.865",
        url="",
        pdf="",
        summary_en="Using more than 2,000 poplar rust samples collected across France over 30 years, we found "
                   "several genetically distinct asexual lineages living alongside the sexual population. One "
                   "dominant lineage has persisted for more than 30 years, and asexual lineages are more common "
                   "in southern France, where winters are milder.",
    ),

    dict(
        slug="2026-fungal-mitochondrial-genomes",
        type="article",
        title="De novo assembly of complete circular mitochondrial genomes from 2,695 fungal species",
        authors=["Sarhan, M. S.", "Abdalrahem, A.", "Maixner, F.", "Fuchsberger, C."],
        date="2026",
        venue="Scientific Data",
        volume="13",
        pages="28",
        doi="10.1038/s41597-025-06447-x",
        url="https://pubmed.ncbi.nlm.nih.gov/41413074/",
        pdf="",
        summary_en="Fungal mitochondrial genomes are still rare in public databases. We built a workflow that "
                   "mines public sequencing data from the Sequence Read Archive and assembles complete, circular "
                   "mitochondrial genomes, recovering them for 2,695 fungal species.",
    ),

    dict(
        slug="2026-regulatory-motifs-non-model-plants",
        type="chapter",
        title="Web-based discovery of regulatory motifs in non-model plants",
        authors=["Ksouri, N.", "Abdalrahem, A.", "Montardit-Tarda, F.", "Castro-Mondragón, J. A.",
                 "van Helden, J.", "Gogorcena, Y.", "Contreras-Moreira, B."],
        date="2026",
        venue="Plant Transcription Factors (J. M. Franco-Zorrilla & C. Martín-Pizarro, eds.). "
              "Methods in Molecular Biology, vol. 2985. Humana, New York",
        volume="2985",
        pages="",
        doi="",
        url="",
        pdf="",
        summary_en="A step-by-step protocol for finding regulatory DNA motifs in plants that lack well-studied "
                   "genomes, using web-based tools.",
    ),

    dict(
        slug="2025-clone-age-distributions",
        type="preprint",
        title="Behind the shadow play: Shedding light on the population genetics of partially clonal "
              "organisms through clone age distributions",
        authors=["Abdalrahem, A.", "Noûs, C.", "Duplessis, S.", "Frey, P.", "Stoeckel, S.", "Halkett, F."],
        date="2025-10",
        venue="bioRxiv",
        volume="",
        pages="",
        doi="10.1101/2025.10.03.680262",
        url="",
        pdf="",
        summary_en="Many organisms reproduce both sexually and clonally, but we know little about how old their "
                   "clones are. With individual-based simulations, we studied how the rate of clonality shapes "
                   "the age of clones and the genetic diversity of populations.",
    ),

    dict(
        slug="2025-equitable-reuse-microbiome-data",
        type="article",
        title="A roadmap for equitable reuse of public microbiome data",
        authors=["Hug, L. A.", "Hatzenpichler, R.", "Moraru, C.", "Soares, A. R.", "Meyer, F.",
                 "Heyder, A.", "Data Reuse Consortium (including Abdalrahem, A.)", "Probst, A. J."],
        date="2025-09-26",
        venue="Nature Microbiology",
        volume="10",
        pages="2384–2395",
        doi="10.1038/s41564-025-02116-2",
        url="",
        pdf="",
        summary_en="Rules for reusing public sequence data are two decades old. Together with a consortium of "
                   "167 microbiome scientists, this paper proposes a roadmap for fair data reuse, including a "
                   "Data Reuse Information (DRI) tag for public sequence data.",
    ),

    dict(
        slug="2025-asexual-lineages-coexistence",
        type="preprint",
        title="Long-lasting coexistence of multiple asexual lineages alongside their sexual counterparts "
              "in a fungal plant pathogen",
        authors=["Abdalrahem, A.", "Andrieux, A.", "Becheler, R.", "Duplessis, S.", "Frey, P.",
                 "Marçais, B.", "Schiffer-Forsyth, K.", "Stoeckel, S.", "Halkett, F."],
        date="2025-03",
        venue="bioRxiv",
        volume="",
        pages="",
        doi="10.1101/2025.03.28.645883",
        url="",
        pdf="",
        summary_en="In the poplar rust fungus, several asexual lineages persist for a long time next to the "
                   "sexual population.",
    ),

]
