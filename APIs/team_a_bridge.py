from __future__ import annotations

import hashlib
import json
import math
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zipfile import ZipFile

import plotly.graph_objs as go
from plotly.subplots import make_subplots


BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"
GRAPHS_DIR = STORAGE_DIR / "graphs"
DISCOVERY_DIR = STORAGE_DIR / "discovery"
UPLOADS_DIR = STORAGE_DIR / "uploads"
EXPORTS_DIR = STORAGE_DIR / "exports"
UPLOAD_REGISTRY = UPLOADS_DIR / "registry.json"

TEAM_A_FORMAT_VERSION = 1
DISCOVERY_ALGORITHMS = ["PCMCI", "DYNOTEARS", "VarLiNGAM", "TCDF", "NGM", "CUTS+"]
LAG_COLORS = [
    "#0EA5E9",
    "#10B981",
    "#8B5CF6",
    "#F59E0B",
    "#EF4444",
    "#06B6D4",
    "#14B8A6",
    "#A855F7",
    "#F97316",
    "#EC4899",
]

for directory in (STORAGE_DIR, GRAPHS_DIR, DISCOVERY_DIR, UPLOADS_DIR, EXPORTS_DIR):
    directory.mkdir(parents=True, exist_ok=True)

if not UPLOAD_REGISTRY.exists():
    UPLOAD_REGISTRY.write_text("{}", encoding="utf-8")


class TeamABridge:
    def __init__(self) -> None:
        self.current_graph_package: dict[str, Any] | None = None
        self.current_graph_name: str | None = None
        self.current_team_b_graph: Any | None = None
        self.team_b_bridge_error: str | None = None
        self.team_b_import_available = False
        self._expert_sim = None
        self._load_team_b_imports()

    def _load_team_b_imports(self) -> None:
        try:
            from graph_ts import ExpertSim  # type: ignore

            self._expert_sim = ExpertSim
            self.team_b_import_available = True
            self.team_b_bridge_error = None
        except Exception as exc:  # pragma: no cover - depends on external Team B package
            self._expert_sim = None
            self.team_b_import_available = False
            self.team_b_bridge_error = str(exc)

    def now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def edge_id(self, node_from: str, node_to: str, lag: int) -> str:
        return f"O%{node_from}%L%{int(lag)}%D%{node_to}"

    def default_graph_name(self) -> str:
        return f"graph-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    def _read_upload_registry(self) -> dict[str, Any]:
        try:
            return json.loads(UPLOAD_REGISTRY.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def _write_upload_registry(self, registry: dict[str, Any]) -> None:
        UPLOAD_REGISTRY.write_text(json.dumps(registry, indent=2), encoding="utf-8")

    def sanitize_graph_name(self, graph_name: str | None) -> str:
        if not graph_name:
            return self.default_graph_name()

        cleaned = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "-" for ch in graph_name.strip())
        cleaned = cleaned.strip("-_")
        return cleaned or self.default_graph_name()

    def lag_color(self, lag: int) -> str:
        return LAG_COLORS[abs(int(lag)) % len(LAG_COLORS)]

    def derive_node_range(self, node: dict[str, Any]) -> list[float]:
        if isinstance(node.get("range"), list) and len(node["range"]) >= 2:
            return [node["range"][0], node["range"][1]]
        if isinstance(node.get("typical_range"), list) and len(node["typical_range"]) >= 2:
            return [node["typical_range"][0], node["typical_range"][1]]

        distribution = node.get("distribution") or {}
        if distribution.get("type") == "uniform":
            return [distribution.get("min", 0), distribution.get("max", 1)]

        mean = distribution.get("mean", 0)
        std_dev = distribution.get("std_dev", 1)
        return [mean - std_dev, mean + std_dev]

    def node_title(self, node: dict[str, Any]) -> str:
        node_copy = {k: v for k, v in node.items() if k not in {"title"}}
        return json.dumps(node_copy, ensure_ascii=True, sort_keys=True)

    def edge_title(self, edge: dict[str, Any]) -> str:
        edge_copy = {k: v for k, v in edge.items() if k not in {"title", "u_range", "u_val_encode", "v_val_encode"}}
        return json.dumps(edge_copy, ensure_ascii=True, sort_keys=True)

    def normalize_node(self, node: dict[str, Any]) -> dict[str, Any]:
        normalized = deepcopy(node)
        node_id = str(normalized.get("id") or normalized.get("nodeName") or normalized.get("label") or self.default_graph_name())
        normalized["id"] = node_id
        normalized["label"] = normalized.get("label") or node_id
        normalized["type"] = normalized.get("type") or "continuous"
        normalized["shape"] = normalized.get("shape") or "circle"
        normalized["mass"] = normalized.get("mass", 0.5)

        if normalized["type"] == "continuous" and "range" not in normalized:
            normalized["range"] = self.derive_node_range(normalized)

        normalized["title"] = self.node_title(normalized)
        return normalized

    def normalize_edge(self, edge: dict[str, Any], nodes_by_id: dict[str, dict[str, Any]]) -> dict[str, Any]:
        normalized = deepcopy(edge)
        normalized["from"] = str(normalized.get("from", ""))
        normalized["to"] = str(normalized.get("to", ""))
        normalized["lag"] = int(normalized.get("lag", 0))
        normalized["id"] = str(normalized.get("id") or self.edge_id(normalized["from"], normalized["to"], normalized["lag"]))
        normalized["arrows"] = normalized.get("arrows") or "to"

        if not isinstance(normalized.get("color"), dict):
            normalized["color"] = {"color": self.lag_color(normalized["lag"])}

        scale = normalized.get("scale")
        if isinstance(scale, (int, float)):
            normalized["scale_sign"] = "+" if scale >= 0 else "-"

        source_node = nodes_by_id.get(normalized["from"], {})
        target_node = nodes_by_id.get(normalized["to"], {})
        normalized["u_range"] = normalized.get("u_range") or self.derive_node_range(source_node)
        normalized["u_val_encode"] = normalized.get("u_val_encode") or source_node.get("val_encode", {})
        normalized["v_val_encode"] = normalized.get("v_val_encode") or target_node.get("val_encode", {})
        normalized["title"] = self.edge_title(normalized)
        return normalized

    def normalize_package(self, payload: dict[str, Any] | None, fallback_name: str | None = None) -> dict[str, Any]:
        payload = deepcopy(payload or {})
        graph = payload.get("graph") or {}
        nodes = graph.get("nodes") or payload.get("nodes") or []
        edges = graph.get("edges") or payload.get("edges") or []

        meta = deepcopy(payload.get("meta") or {})
        graph_name = self.sanitize_graph_name(meta.get("graph_name") or payload.get("graph_name") or fallback_name)
        meta["graph_name"] = graph_name
        meta["team_a_format_version"] = TEAM_A_FORMAT_VERSION
        meta["updated_at"] = self.now_iso()
        meta["team_b_available"] = self.team_b_import_available
        if self.team_b_bridge_error and not meta.get("team_b_error"):
            meta["team_b_error"] = self.team_b_bridge_error

        normalized_nodes = [self.normalize_node(node) for node in nodes]
        nodes_by_id = {node["id"]: node for node in normalized_nodes}
        normalized_edges = [self.normalize_edge(edge, nodes_by_id) for edge in edges]

        lags = sorted({int(edge.get("lag", 0)) for edge in normalized_edges})
        edge_expert_map = deepcopy(payload.get("edge_expert_map") or {})
        edge_confidence_map = deepcopy(payload.get("edge_confidence_map") or {})

        for edge in normalized_edges:
            edge_id = edge["id"]
            if edge_id not in edge_expert_map and isinstance(edge.get("experts"), list):
                edge_expert_map[edge_id] = edge["experts"]
            if edge_id not in edge_confidence_map and isinstance(edge.get("confidence"), (int, float)):
                edge_confidence_map[edge_id] = float(edge["confidence"])

        package = {
            "graph": {
                "nodes": normalized_nodes,
                "edges": normalized_edges,
            },
            "lags": lags,
            "meta": meta,
            "edge_expert_map": edge_expert_map,
            "edge_confidence_map": edge_confidence_map,
        }
        return package

    def new_graph_package(self, graph_name: str) -> dict[str, Any]:
        return self.normalize_package(
            {
                "graph_name": graph_name,
                "graph": {"nodes": [], "edges": []},
                "meta": {
                    "graph_name": graph_name,
                    "source": "team_a_new_graph",
                    "is_placeholder": False,
                    "placeholder_label": None,
                    "placeholder_message": None,
                },
            },
            fallback_name=graph_name,
        )

    def placeholder_graph_package(self, graph_name: str, source: str, message: str) -> dict[str, Any]:
        seed = int(hashlib.sha256(graph_name.encode("utf-8")).hexdigest()[:8], 16)
        base_nodes = ["A", "B", "C", "D"]
        nodes = []
        for index, node_name in enumerate(base_nodes):
            distribution_min = (seed % 5) + index
            distribution_max = distribution_min + 5
            nodes.append(
                {
                    "id": node_name,
                    "label": node_name,
                    "type": "continuous",
                    "aggregation_mode": "sum",
                    "distribution": {
                        "type": "uniform",
                        "min": distribution_min,
                        "max": distribution_max,
                    },
                    "typical_range": [distribution_min, distribution_max],
                    "memo": f"PLACEHOLDER graph node generated by Team A for {graph_name}.",
                    "placeholder_origin": "team_a_placeholder",
                }
            )

        edges = [
            {
                "from": "A",
                "to": "B",
                "lag": 1,
                "input_len": 1,
                "scale": 0.8,
                "effect_len": 1,
                "memo": "PLACEHOLDER edge generated by Team A while Team B graph loading bridge is missing.",
                "experts": ["Team A Placeholder"],
                "confidence": 0.78,
                "placeholder_origin": "team_a_placeholder",
            },
            {
                "from": "B",
                "to": "C",
                "lag": 2,
                "input_len": 1,
                "scale": -0.4,
                "effect_len": 1,
                "memo": "PLACEHOLDER edge generated by Team A while Team B graph loading bridge is missing.",
                "experts": ["Team A Placeholder"],
                "confidence": 0.74,
                "placeholder_origin": "team_a_placeholder",
            },
            {
                "from": "C",
                "to": "D",
                "lag": 1,
                "input_len": 1,
                "scale": 0.6,
                "effect_len": 2,
                "memo": "PLACEHOLDER edge generated by Team A while Team B graph loading bridge is missing.",
                "experts": ["Team A Placeholder"],
                "confidence": 0.81,
                "placeholder_origin": "team_a_placeholder",
            },
        ]

        return self.normalize_package(
            {
                "graph_name": graph_name,
                "graph": {"nodes": nodes, "edges": edges},
                "meta": {
                    "graph_name": graph_name,
                    "source": source,
                    "is_placeholder": True,
                    "placeholder_label": "Team A Placeholder",
                    "placeholder_message": message,
                },
            },
            fallback_name=graph_name,
        )

    def list_graphs(self) -> list[str]:
        names = {path.stem for path in GRAPHS_DIR.glob("*.json")}
        registry = self._read_upload_registry()
        names.update(registry.keys())
        return sorted(names)

    def graph_file(self, graph_name: str) -> Path:
        return GRAPHS_DIR / f"{self.sanitize_graph_name(graph_name)}.json"

    def save_team_a_graph(self, package: dict[str, Any]) -> dict[str, Any]:
        normalized = self.normalize_package(package)
        normalized["meta"]["source"] = normalized["meta"].get("source") or "team_a_saved_graph"
        normalized["meta"]["saved_at"] = self.now_iso()

        self.graph_file(normalized["meta"]["graph_name"]).write_text(
            json.dumps(normalized, indent=2),
            encoding="utf-8",
        )

        self.current_graph_package = normalized
        self.current_graph_name = normalized["meta"]["graph_name"]

        return normalized

    def load_team_a_graph(self, graph_name: str) -> dict[str, Any] | None:
        path = self.graph_file(graph_name)
        if not path.exists():
            return None

        data = json.loads(path.read_text(encoding="utf-8"))
        package = self.normalize_package(data, fallback_name=graph_name)
        package["meta"]["source"] = package["meta"].get("source") or "team_a_saved_graph"
        return package

    def register_current_graph(self, package: dict[str, Any]) -> dict[str, Any]:
        normalized = self.normalize_package(package)
        self.current_graph_package = normalized
        self.current_graph_name = normalized["meta"]["graph_name"]
        return normalized

    def current_graph(self) -> dict[str, Any] | None:
        return deepcopy(self.current_graph_package)

    def upload_graph_zip(self, file_storage: Any) -> dict[str, Any]:
        graph_name = self.sanitize_graph_name(Path(file_storage.filename).stem)
        graph_dir = UPLOADS_DIR / graph_name
        graph_dir.mkdir(parents=True, exist_ok=True)
        archive_path = graph_dir / Path(file_storage.filename).name
        file_storage.save(archive_path)

        try:
            with ZipFile(archive_path, "r") as archive:
                archive.extractall(graph_dir)
        except Exception:
            # Keep the original archive around even if extraction fails.
            pass

        registry = self._read_upload_registry()
        registry[graph_name] = {
            "graph_name": graph_name,
            "uploaded_at": self.now_iso(),
            "archive_path": str(archive_path),
            "directory": str(graph_dir),
        }
        self._write_upload_registry(registry)

        return {
            "graph_name": graph_name,
            "bridge_meta": {
                "is_placeholder": not self.team_b_import_available,
                "placeholder_label": "Team A Placeholder" if not self.team_b_import_available else None,
                "message": (
                    "Upload accepted. Team B graph loader is not available in this environment, "
                    "so load will fall back to Team A placeholder data."
                ),
            },
        }

    def _try_load_team_b_graph(self, graph_name: str) -> dict[str, Any] | None:
        if not self.team_b_import_available or self._expert_sim is None:
            return None

        registry = self._read_upload_registry()
        item = registry.get(graph_name)
        if not item:
            return None

        graph_dir = Path(item["directory"])
        try:
            team_b_graph = self._expert_sim.from_path(graph_dir)  # type: ignore[attr-defined]
        except Exception as exc:  # pragma: no cover - depends on external Team B package
            self.team_b_bridge_error = str(exc)
            self.current_team_b_graph = None
            return None

        self.current_team_b_graph = team_b_graph

        nodes = []
        for node_id, attrs in team_b_graph.nodes(data=True):
            node_data = deepcopy(attrs)
            node_data["id"] = node_id
            nodes.append(node_data)

        edges = []
        for node_from, node_to, lag, attrs in team_b_graph.edges(keys=True, data=True):
            edge_data = deepcopy(attrs)
            edge_data["from"] = node_from
            edge_data["to"] = node_to
            edge_data["lag"] = lag
            edges.append(edge_data)

        # TODO(team-b): replace this direct graph iteration bridge with Team B's stable
        # web-facing serializer once that contract is available.
        package = self.normalize_package(
            {
                "graph_name": graph_name,
                "graph": {"nodes": nodes, "edges": edges},
                "meta": {
                    "graph_name": graph_name,
                    "source": "team_b_runtime_graph",
                    "is_placeholder": False,
                    "placeholder_label": None,
                    "placeholder_message": None,
                },
            },
            fallback_name=graph_name,
        )
        return package

    def load_graph(self, graph_name: str) -> dict[str, Any]:
        graph_name = self.sanitize_graph_name(graph_name)

        saved_graph = self.load_team_a_graph(graph_name)
        if saved_graph is not None:
            self.current_team_b_graph = None
            return self.register_current_graph(saved_graph)

        team_b_graph = self._try_load_team_b_graph(graph_name)
        if team_b_graph is not None:
            return self.register_current_graph(team_b_graph)

        registry = self._read_upload_registry()
        if graph_name in registry:
            package = self.placeholder_graph_package(
                graph_name,
                source="team_a_upload_placeholder",
                message=(
                    "Team B graph loading is not available for this uploaded graph yet. "
                    "Team A is returning placeholder graph data with the same web contract."
                ),
            )
            self.current_team_b_graph = None
            return self.register_current_graph(package)

        package = self.new_graph_package(graph_name)
        return self.register_current_graph(package)

    def save_graph_contract(self, payload: dict[str, Any]) -> dict[str, Any]:
        graph_payload = payload.get("graph_payload") or payload
        graph_name = payload.get("graph_name") or graph_payload.get("graph_name") or graph_payload.get("meta", {}).get("graph_name")
        package = self.normalize_package(graph_payload, fallback_name=graph_name)
        saved = self.save_team_a_graph(package)

        # TODO(team-b): bridge Team A canonical graph payload into Team B's native
        # save-graph suite once Team B provides the stable callable/API contract.
        return {
            "graph_name": saved["meta"]["graph_name"],
            "saved_path": str(self.graph_file(saved["meta"]["graph_name"])),
            "graph_payload": saved,
            "bridge_meta": {
                "team_a_saved": True,
                "team_b_pending": True,
                "is_placeholder": False,
                "message": "Saved using Team A canonical JSON. Team B native save bridge is still pending.",
            },
        }

    def export_graph_contract(self, payload: dict[str, Any]) -> dict[str, Any]:
        graph_payload = payload.get("graph_payload") or payload
        graph_name = payload.get("graph_name") or graph_payload.get("graph_name") or graph_payload.get("meta", {}).get("graph_name")
        package = self.normalize_package(graph_payload, fallback_name=graph_name)
        export_name = f"{package['meta']['graph_name']}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        export_path = EXPORTS_DIR / export_name
        export_path.write_text(json.dumps(package, indent=2), encoding="utf-8")
        return {
            "graph_name": package["meta"]["graph_name"],
            "export_path": str(export_path),
            "bridge_meta": {
                "is_placeholder": False,
                "message": "Exported Team A canonical graph payload.",
            },
        }

    def _placeholder_simulation_series(self, node_index: int, series_length: int, edge_count: int) -> list[float]:
        amplitude = 1 + node_index * 0.35 + edge_count * 0.1
        phase = node_index * 0.7
        drift = edge_count * 0.02
        return [
            round(
                amplitude * math.sin((step / max(2, node_index + 2)) + phase)
                + drift * step
                + math.cos((step / 7) + phase) * 0.15,
                4,
            )
            for step in range(series_length)
        ]

    def placeholder_plotly(self, graph_payload: dict[str, Any], series_length: int) -> dict[str, Any]:
        package = self.normalize_package(graph_payload)
        nodes = package["graph"]["nodes"]
        edges = package["graph"]["edges"]

        fig = make_subplots(
            rows=max(1, len(nodes)),
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
        )

        x_axis = list(range(series_length))
        if not nodes:
            fig.add_trace(go.Scatter(x=x_axis, y=[0 for _ in x_axis], name="Placeholder"), row=1, col=1)
            fig.update_yaxes(title_text="Placeholder", row=1, col=1)
        else:
            for index, node in enumerate(nodes, start=1):
                incoming_edges = [edge for edge in edges if edge.get("to") == node["id"]]
                y_values = self._placeholder_simulation_series(index - 1, series_length, len(incoming_edges))
                fig.add_trace(go.Scatter(x=x_axis, y=y_values, name=node["id"], mode="lines"), row=index, col=1)
                fig.update_yaxes(title_text=node["id"], row=index, col=1)

        fig.update_layout(
            margin=dict(l=40, r=10, t=20, b=10),
            autosize=True,
            paper_bgcolor="#F9FAFB",
            plot_bgcolor="#FFFFFF",
        )

        return {
            "data": fig.to_dict()["data"],
            "layout": fig.to_dict()["layout"],
            "bridge_meta": {
                "is_placeholder": True,
                "placeholder_label": "Team A Placeholder",
                "message": (
                    "Simulation is currently generated by Team A placeholder logic. "
                    "TODO team B: expose Team B simulation against the Team A graph contract."
                ),
            },
        }

    def simulate_contract(self, payload: dict[str, Any]) -> dict[str, Any]:
        sim_length = int(payload.get("len", 100))
        graph_payload = payload.get("graph_payload") or self.current_graph() or self.new_graph_package(self.default_graph_name())

        # TODO(team-b): convert Team A canonical graph payload back into Team B's runtime
        # simulation object when Team B provides the supported graph-construction API.
        return self.placeholder_plotly(graph_payload, sim_length)

    def _deterministic_confidence(self, algorithm: str, index: int) -> float:
        digest = hashlib.sha256(f"{algorithm}-{index}".encode("utf-8")).hexdigest()
        raw = int(digest[:4], 16)
        return round(0.55 + (raw % 40) / 100, 2)

    def placeholder_discovery_results(self, graph_payload: dict[str, Any], algorithm: str) -> dict[str, Any]:
        package = self.normalize_package(graph_payload)
        nodes = package["graph"]["nodes"]
        edges = package["graph"]["edges"]
        node_ids = [node["id"] for node in nodes]
        suggestions = []
        seen = set()

        for index, edge in enumerate(edges[:6]):
            item = {
                "from": edge["from"],
                "to": edge["to"],
                "lag": int(edge.get("lag", 0)),
                "weight": round(0.45 + index * 0.07, 2),
                "confidence": self._deterministic_confidence(algorithm, index),
                "placeholder_origin": "team_a_placeholder",
            }
            suggestions.append(item)
            seen.add((item["from"], item["to"], item["lag"]))

        if len(node_ids) >= 3:
            candidate_lag = 1 + (len(algorithm) % 3)
            extra = (node_ids[0], node_ids[2], candidate_lag)
            if extra not in seen:
                suggestions.append(
                    {
                        "from": extra[0],
                        "to": extra[1],
                        "lag": extra[2],
                        "weight": 0.61,
                        "confidence": self._deterministic_confidence(algorithm, len(suggestions)),
                        "placeholder_origin": "team_a_placeholder",
                    }
                )

        if not suggestions and len(node_ids) >= 2:
            suggestions.append(
                {
                    "from": node_ids[0],
                    "to": node_ids[1],
                    "lag": 1,
                    "weight": 0.58,
                    "confidence": 0.73,
                    "placeholder_origin": "team_a_placeholder",
                }
            )

        results = {
            "algorithm": algorithm,
            "timestamp": self.now_iso(),
            "status": "completed",
            "metrics": {
                "f1_score": round(0.7 + (len(algorithm) % 10) / 100, 2),
                "precision": round(0.74 + (len(suggestions) % 10) / 100, 2),
                "recall": round(0.68 + (len(node_ids) % 10) / 100, 2),
                "sid": round(8.5 + len(edges) * 0.4, 1),
                "runtime": round(1.8 + len(nodes) * 0.35, 2),
            },
            "edges": suggestions,
            "parameters": {
                "placeholder": True,
                "team_a_format_version": TEAM_A_FORMAT_VERSION,
            },
            "bridge_meta": {
                "is_placeholder": True,
                "placeholder_label": "Team A Placeholder",
                "message": (
                    f"{algorithm} results are placeholder discovery suggestions from Team A. "
                    "TODO team B: implement real discovery against the Team A graph contract."
                ),
            },
        }
        return results

    def run_discovery_contract(self, payload: dict[str, Any]) -> dict[str, Any]:
        algorithm = payload.get("algorithm") or DISCOVERY_ALGORITHMS[0]
        graph_payload = payload.get("graph_payload") or self.current_graph() or self.new_graph_package(self.default_graph_name())
        job_id = f"job_{int(datetime.now().timestamp() * 1000)}_{algorithm.lower()}"
        results = self.placeholder_discovery_results(graph_payload, algorithm)
        results["job_id"] = job_id

        result_path = DISCOVERY_DIR / f"{job_id}.json"
        result_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

        return {
            "job_id": job_id,
            "algorithm": algorithm,
            "status": "completed",
            "bridge_meta": results["bridge_meta"],
        }

    def discovery_status_contract(self, job_id: str) -> dict[str, Any]:
        path = DISCOVERY_DIR / f"{job_id}.json"
        return {
            "job_id": job_id,
            "status": "completed" if path.exists() else "missing",
        }

    def discovery_results_contract(self, job_id: str) -> dict[str, Any] | None:
        path = DISCOVERY_DIR / f"{job_id}.json"
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def get_node(self, node_name: str) -> dict[str, Any] | None:
        if not self.current_graph_package:
            return None
        for node in self.current_graph_package["graph"]["nodes"]:
            if node["id"] == node_name:
                return deepcopy(node)
        return None

    def get_edge(self, node_from: str, node_to: str, lag: int) -> dict[str, Any] | None:
        if not self.current_graph_package:
            return None
        for edge in self.current_graph_package["graph"]["edges"]:
            if edge["from"] == node_from and edge["to"] == node_to and int(edge["lag"]) == int(lag):
                return deepcopy(edge)
        return None

    def add_node(self, payload: dict[str, Any]) -> dict[str, Any]:
        package = self.current_graph() or self.new_graph_package(self.default_graph_name())
        node_name = payload["nodeName"]
        attr = deepcopy(payload.get("attr") or {})
        attr["id"] = node_name

        existing = [node for node in package["graph"]["nodes"] if node["id"] == node_name]
        if existing:
            raise ValueError(f"Node '{node_name}' already exists")

        package["graph"]["nodes"].append(attr)
        package = self.register_current_graph(package)
        return self.get_node(node_name) or {}

    def update_node(self, payload: dict[str, Any]) -> dict[str, Any]:
        package = self.current_graph() or self.new_graph_package(self.default_graph_name())
        old_node_name = payload.get("oldNodeName") or payload.get("nodeName")
        new_node_name = payload.get("nodeName")
        attr = deepcopy(payload.get("attr") or {})
        attr["id"] = new_node_name

        nodes = package["graph"]["nodes"]
        node_index = next((index for index, node in enumerate(nodes) if node["id"] == old_node_name), None)
        if node_index is None:
            raise ValueError(f"Node '{old_node_name}' does not exist")

        nodes[node_index] = attr
        if old_node_name != new_node_name:
            for edge in package["graph"]["edges"]:
                if edge["from"] == old_node_name:
                    edge["from"] = new_node_name
                if edge["to"] == old_node_name:
                    edge["to"] = new_node_name
                if edge.get("source_algorithm"):
                    edge["id"] = f"{edge['from']}-{edge['to']}-{edge['lag']}-{edge['source_algorithm']}"
                else:
                    edge["id"] = self.edge_id(edge["from"], edge["to"], edge["lag"])

        package = self.register_current_graph(package)
        return self.get_node(new_node_name) or {}

    def remove_node(self, node_name: str) -> None:
        if not self.current_graph_package:
            raise ValueError("No graph loaded")

        package = self.current_graph()
        package["graph"]["nodes"] = [node for node in package["graph"]["nodes"] if node["id"] != node_name]
        package["graph"]["edges"] = [
            edge
            for edge in package["graph"]["edges"]
            if edge["from"] != node_name and edge["to"] != node_name
        ]
        self.register_current_graph(package)

    def add_edge(self, payload: dict[str, Any]) -> dict[str, Any]:
        package = self.current_graph() or self.new_graph_package(self.default_graph_name())
        attr = deepcopy(payload.get("attr") or {})
        attr["from"] = payload["from"]
        attr["to"] = payload["to"]
        attr["lag"] = int(payload["lag"])
        attr["id"] = attr.get("id") or self.edge_id(attr["from"], attr["to"], attr["lag"])

        if any(edge["id"] == attr["id"] for edge in package["graph"]["edges"]):
            raise ValueError(f"Edge '{attr['id']}' already exists")

        package["graph"]["edges"].append(attr)
        package = self.register_current_graph(package)
        return deepcopy(next(edge for edge in package["graph"]["edges"] if edge["id"] == attr["id"]))

    def update_edge(self, payload: dict[str, Any]) -> dict[str, Any]:
        package = self.current_graph() or self.new_graph_package(self.default_graph_name())
        old_edge_id = payload.get("oldEdgeId") or self.edge_id(payload["from"], payload["to"], int(payload.get("old_lag", payload["lag"])))
        attr = deepcopy(payload.get("attr") or {})
        attr["from"] = payload["from"]
        attr["to"] = payload["to"]
        attr["lag"] = int(payload["lag"])
        attr["id"] = payload.get("id") or attr.get("id") or self.edge_id(attr["from"], attr["to"], attr["lag"])

        edges = package["graph"]["edges"]
        edge_index = next((index for index, edge in enumerate(edges) if edge["id"] == old_edge_id), None)
        if edge_index is None:
            raise ValueError(f"Edge '{old_edge_id}' does not exist")

        edges[edge_index] = attr
        package = self.register_current_graph(package)
        return deepcopy(next(edge for edge in package["graph"]["edges"] if edge["id"] == attr["id"]))

    def remove_edge(self, edge_id: str | None = None, node_from: str | None = None, node_to: str | None = None, lag: int | None = None) -> None:
        if not self.current_graph_package:
            raise ValueError("No graph loaded")

        package = self.current_graph()
        resolved_edge_id = edge_id or self.edge_id(str(node_from), str(node_to), int(lag))
        package["graph"]["edges"] = [edge for edge in package["graph"]["edges"] if edge["id"] != resolved_edge_id]
        self.register_current_graph(package)


bridge = TeamABridge()
