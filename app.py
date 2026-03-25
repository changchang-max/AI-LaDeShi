from flask import Flask, request, jsonify, render_template
import os
import json
from parser import parse_file
from graph_builder import build_graph

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".pptx"}

# 全局存储当前图谱数据
graph_data = {"nodes": [], "edges": [], "keyword_map": {}}


def allowed(filename):
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "未选择文件"}), 400

    all_paragraphs = []
    uploaded_names = []

    for f in files:
        if not allowed(f.filename):
            return jsonify({"error": f"不支持的格式: {f.filename}"}), 400
        path = os.path.join(UPLOAD_FOLDER, f.filename)
        f.save(path)
        try:
            paragraphs = parse_file(path)
            all_paragraphs.extend(paragraphs)
            uploaded_names.append(f.filename)
        except Exception as e:
            return jsonify({"error": f"解析失败 {f.filename}: {str(e)}"}), 500

    if not all_paragraphs:
        return jsonify({"error": "文档内容为空"}), 400

    global graph_data
    graph_data = build_graph(all_paragraphs)

    return jsonify({
        "files": uploaded_names,
        "node_count": len(graph_data["nodes"]),
        "edge_count": len(graph_data["edges"])
    })


@app.route("/graph")
def get_graph():
    return jsonify({
        "nodes": graph_data["nodes"],
        "edges": graph_data["edges"]
    })


@app.route("/keyword/<keyword>")
def get_keyword_context(keyword):
    paras = graph_data["keyword_map"].get(keyword, [])
    return jsonify({"keyword": keyword, "paragraphs": paras})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
