from flask import Flask, jsonify, request
from flask_cors import CORS
from pathlib import Path
from werkzeug.utils import secure_filename

from team_a_bridge import DISCOVERY_ALGORITHMS, bridge


ALLOWED_EXTENSIONS = {".zip"}

app = Flask(__name__)

CORS(
    app,
    resources={r"/*": {"origins": "*"}},
    allow_headers=["Content-Type", "Authorization"],
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    supports_credentials=False,
)


def json_error(message: str, status_code: int = 400):
    return jsonify({"error": message}), status_code


@app.route("/api/all_graphs", methods=["POST"])
def all_graphs():
    return jsonify(bridge.list_graphs()), 200


@app.route("/api/new", methods=["POST"])
def create_graph():
    payload = request.get_json(silent=True) or {}
    graph_name = payload.get("graph_name")
    package = bridge.new_graph_package(graph_name or bridge.default_graph_name())
    package = bridge.register_current_graph(package)
    return jsonify(package), 200


@app.route("/api/load_graph", methods=["POST"])
def load_graph():
    payload = request.get_json(silent=True) or {}
    graph_name = payload.get("graph_name")
    if not graph_name:
        return json_error('Missing "graph_name" in request body.')

    package = bridge.load_graph(graph_name)
    return jsonify(package), 200


@app.route("/api/upload", methods=["POST", "OPTIONS"])
def upload_file():
    if request.method == "OPTIONS":
        return "", 204

    if "file" not in request.files:
        return json_error("No file part")

    file = request.files["file"]
    if file.filename == "":
        return json_error("No selected file")

    if Path(secure_filename(file.filename)).suffix.lower() not in ALLOWED_EXTENSIONS:
        return json_error("Only .zip uploads are supported")

    result = bridge.upload_graph_zip(file)
    return jsonify(result), 200


@app.route("/api/data", methods=["GET"])
def get_current_data():
    package = bridge.current_graph()
    if package is None:
        return json_error("No graph loaded", status_code=404)
    return jsonify(package), 200


@app.route("/api/save_graph", methods=["POST"])
def save_graph():
    payload = request.get_json(silent=True) or {}
    result = bridge.save_graph_contract(payload)
    return jsonify(result), 200


@app.route("/api/export_graph", methods=["POST"])
def export_graph():
    payload = request.get_json(silent=True) or {}
    result = bridge.export_graph_contract(payload)
    return jsonify(result), 200


@app.route("/api/edit/add_node", methods=["POST"])
def add_node():
    payload = request.get_json(silent=True) or {}
    if "nodeName" not in payload:
        return json_error('Missing "nodeName" in request body.')

    try:
        result = bridge.add_node(payload)
    except Exception as exc:
        return json_error(str(exc))
    return jsonify(result), 200


@app.route("/api/query/get_node", methods=["POST"])
def get_node():
    payload = request.get_json(silent=True) or {}
    if "nodeName" not in payload:
        return json_error('Missing "nodeName" in request body.')

    result = bridge.get_node(payload["nodeName"])
    if result is None:
        return json_error("Node not found", status_code=404)
    return jsonify(result), 200


@app.route("/api/edit/update_node", methods=["POST"])
def update_node():
    payload = request.get_json(silent=True) or {}
    if "nodeName" not in payload:
        return json_error('Missing "nodeName" in request body.')

    try:
        result = bridge.update_node(payload)
    except Exception as exc:
        return json_error(str(exc))
    return jsonify(result), 200


@app.route("/api/edit/remove_node", methods=["POST"])
def remove_node():
    payload = request.get_json(silent=True) or {}
    if "nodeName" not in payload:
        return json_error('Missing "nodeName" in request body.')

    try:
        bridge.remove_node(payload["nodeName"])
    except Exception as exc:
        return json_error(str(exc))
    return jsonify({"status": "success"}), 200


@app.route("/api/edit/add_edge", methods=["POST"])
def add_edge():
    payload = request.get_json(silent=True) or {}
    if not all(key in payload for key in ("from", "to", "lag")):
        return json_error('Missing one of "from", "to", or "lag" in request body.')

    try:
        result = bridge.add_edge(payload)
    except Exception as exc:
        return json_error(str(exc))
    return jsonify(result), 200


@app.route("/api/query/get_edge", methods=["POST"])
def get_edge():
    payload = request.get_json(silent=True) or {}
    if not all(key in payload for key in ("u", "v", "lag")):
        return json_error('Missing one of "u", "v", or "lag" in request body.')

    result = bridge.get_edge(payload["u"], payload["v"], int(payload["lag"]))
    if result is None:
        return json_error("Edge not found", status_code=404)
    return jsonify(result), 200


@app.route("/api/edit/update_edge", methods=["POST"])
def update_edge():
    payload = request.get_json(silent=True) or {}
    if not all(key in payload for key in ("from", "to", "lag")):
        return json_error('Missing one of "from", "to", or "lag" in request body.')

    try:
        result = bridge.update_edge(payload)
    except Exception as exc:
        return json_error(str(exc))
    return jsonify(result), 200


@app.route("/api/edit/remove_edge", methods=["POST"])
def remove_edge():
    payload = request.get_json(silent=True) or {}
    if not payload.get("eid") and not all(key in payload for key in ("from", "to", "lag")):
        return json_error('Missing "eid" or ("from", "to", "lag") in request body.')

    try:
        bridge.remove_edge(
            edge_id=payload.get("eid"),
            node_from=payload.get("from"),
            node_to=payload.get("to"),
            lag=payload.get("lag"),
        )
    except Exception as exc:
        return json_error(str(exc))
    return jsonify({"status": "success"}), 200


@app.route("/api/plotly", methods=["POST"])
def get_plotly_json():
    payload = request.get_json(silent=True) or {}
    if "len" not in payload:
        return json_error('Missing "len" in request body.')

    result = bridge.simulate_contract(payload)
    return jsonify(result), 200


@app.route("/api/sim_plot", methods=["POST"])
def get_sim_plot():
    payload = request.get_json(silent=True) or {}
    if "len" not in payload:
        return json_error('Missing "len" in request body.')

    result = bridge.simulate_contract(payload)
    return jsonify(result), 200


@app.route("/api/discovery/algorithms", methods=["GET"])
def get_discovery_algorithms():
    return jsonify({"algorithms": DISCOVERY_ALGORITHMS}), 200


@app.route("/api/discovery/run", methods=["POST"])
def run_discovery():
    payload = request.get_json(silent=True) or {}
    if "algorithm" not in payload:
        return json_error('Missing "algorithm" in request body.')

    result = bridge.run_discovery_contract(payload)
    return jsonify(result), 200


@app.route("/api/discovery/status/<job_id>", methods=["GET"])
def discovery_status(job_id: str):
    return jsonify(bridge.discovery_status_contract(job_id)), 200


@app.route("/api/discovery/results/<job_id>", methods=["GET"])
def discovery_results(job_id: str):
    result = bridge.discovery_results_contract(job_id)
    if result is None:
        return json_error("Discovery result not found", status_code=404)
    return jsonify(result), 200


if __name__ == "__main__":
    app.run(debug=True, port=5001)
