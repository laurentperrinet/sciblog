"""Inject a tag co-occurrence graph into the tags overview page.

The signal ``generate_classification_overview`` is sent right before the
``tags.tmpl`` page is rendered.  This handler computes a compact JSON
document describing the most frequent tags and their pairwise co-occurrence
(posts that carry both tags) and stores it in ``context['tag_graph']`` for the
template to embed in the page.

Only ``is_post`` entries that are published (``use_in_feeds``) are counted,
which matches the taxonomy pages: the graph and the list below it always tell
the same story.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict

import blinker

from nikola.plugin_categories import SignalHandler

#: Maximum number of nodes kept in the graph.  Beyond this, the layout stops
#: being readable; the full tag list is still rendered below it.
MAX_NODES = 48

#: Minimum number of shared posts for an edge to be drawn.
MIN_EDGE_WEIGHT = 1


class TagGraph(SignalHandler):
    """Provide a tag co-occurrence graph for the tags overview."""

    name = "tag_graph"

    def __init__(self):
        super().__init__()
        blinker.signal("generate_classification_overview").connect(self._inject)

    def _inject(self, data):
        site = data.get("site")
        context = data.get("context")
        lang = data.get("lang")
        if not site or not context or not lang:
            return

        # Only inject into the tag overview (not the category overview): the
        # template reads the graph only when this key is present.
        taxonomy = data.get("classification_name")
        if taxonomy != "tag":
            return

        counts = Counter()
        cooccur = defaultdict(int)
        for post in site.timeline:
            if not post.is_post or not post.use_in_feeds:
                continue
            try:
                tags = post.tags_for_language(lang)
            except Exception:
                continue
            tags = list(dict.fromkeys(t for t in tags if t))
            if not tags:
                continue
            for tag in tags:
                counts[tag] += 1
            for i, a in enumerate(tags):
                for b in tags[i + 1:]:
                    key = (a, b) if a < b else (b, a)
                    cooccur[key] += 1

        if not counts:
            context["tag_graph"] = "{}"
            return

        top = counts.most_common(MAX_NODES)
        top_names = [name for name, _ in top]
        top_set = set(top_names)
        count_map = dict(top)

        # Compute links relative to the overview page (e.g. "python.html"),
        # exactly like the badge links in the template.  The signal carries
        # the output path of the rendered page; fall back to the tag index.
        output_name = data.get("output_name")
        output_folder = site.config.get("OUTPUT_FOLDER")
        if output_name and output_folder and output_name.startswith(output_folder):
            url_part = output_name[len(output_folder) + 1:]
        else:
            url_part = "categories/index.html"
        src = "/" + url_part

        nodes = []
        for name, count in top:
            dst = site.link("tag", name, lang)
            try:
                link = site.url_replacer(src, dst, lang)
            except Exception:
                link = dst
            nodes.append({
                "name": name,
                "count": count,
                "link": link,
            })

        edges = []
        for (a, b), weight in cooccur.items():
            if a in top_set and b in top_set and weight >= MIN_EDGE_WEIGHT:
                edges.append({"source": a, "target": b, "weight": weight})

        # Sort by count so the graph's layout is deterministic.
        nodes.sort(key=lambda n: (-n["count"], n["name"]))

        context["tag_graph"] = json.dumps({"nodes": nodes, "edges": edges})
