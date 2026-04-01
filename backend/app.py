"""
BreastPredictIA — Flask API Backend
=====================================
Run:
    pip install -r requirements.txt
    python app.py

Frontend runs on: http://localhost:5173
Backend  runs on: http://localhost:5000
"""

import os, json, uuid, io
from flask import Flask, request, jsonify, send_file, abort
from flask_cors import CORS
from werkzeug.utils import secure_filename
import database as db
import ai_engine
import pdf_report

app = Flask(__name__)
CORS(app)
app.secret_key = 'breastpredict-secret-2024'

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXT   = {'png', 'jpg', 'jpeg', 'tiff', 'tif', 'bmp', 'webp', 'dcm'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT

db.init_db()


# ── Patients ──────────────────────────────────────────────────

@app.route('/api/patients', methods=['GET'])
def list_patients():
    return jsonify(db.get_all_patients())

@app.route('/api/patients/<int:pid>', methods=['GET'])
def get_patient(pid):
    p, scans = db.get_patient(pid)
    if not p: abort(404)
    return jsonify({'patient': p, 'scans': scans})

@app.route('/api/patients', methods=['POST'])
def create_patient():
    data = request.get_json()
    pid  = db.create_patient(data)
    return jsonify({'id': pid}), 201

@app.route('/api/patients/<int:pid>', methods=['PUT'])
def update_patient(pid):
    data = request.get_json()
    db.update_patient(pid, data)
    return jsonify({'success': True})

@app.route('/api/patients/<int:pid>', methods=['DELETE'])
def delete_patient(pid):
    db.delete_patient(pid)
    return jsonify({'success': True})


# ── Scans ─────────────────────────────────────────────────────

@app.route('/api/patients/<int:pid>/upload', methods=['POST'])
def upload_scan(pid):
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    f = request.files['file']
    if not f.filename or not allowed(f.filename):
        return jsonify({'error': 'Invalid file type'}), 400
    ext   = f.filename.rsplit('.', 1)[1].lower()
    fname = f"{uuid.uuid4().hex}.{ext}"
    fpath = os.path.join(UPLOAD_FOLDER, fname)
    f.save(fpath)
    sid = db.create_scan(pid, fname)
    return jsonify({'scan_id': sid, 'filename': fname})

@app.route('/api/scans/<int:sid>', methods=['GET'])
def get_scan(sid):
    scan = db.get_scan(sid)
    if not scan: abort(404)
    if scan.get('zones') and isinstance(scan['zones'], str):
        try:    scan['zones'] = json.loads(scan['zones'])
        except: scan['zones'] = []
    return jsonify(scan)

@app.route('/uploads/<filename>')
def serve_upload(filename):
    return send_file(os.path.join(UPLOAD_FOLDER, filename))

@app.route('/api/notes/<int:sid>', methods=['POST'])
def save_notes(sid):
    data = request.get_json()
    db.save_doctor_notes(sid, data.get('notes', ''), data.get('annotations', []))
    return jsonify({'success': True})


# ── AI Analysis ───────────────────────────────────────────────

@app.route('/api/analyze/<int:sid>', methods=['POST'])
def analyze(sid):
    scan = db.get_scan(sid)
    if not scan: return jsonify({'error': 'Scan not found'}), 404
    img_path = os.path.join(UPLOAD_FOLDER, scan['filename'])
    if not os.path.exists(img_path):
        return jsonify({'error': 'Image file missing'}), 404
    try:
        result = ai_engine.analyze(img_path)
        db.save_result(sid, result)
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/scans/<int:sid>/report')
def export_report(sid):
    scan = db.get_scan(sid)
    if not scan: abort(404)
    p, _ = db.get_patient(scan['patient_id'])
    if scan.get('zones') and isinstance(scan['zones'], str):
        try:    scan['zones'] = json.loads(scan['zones'])
        except: scan['zones'] = []
    pdf_bytes = pdf_report.generate_pdf(p, scan, scan)
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"report_{scan['patient_name'].replace(' ','_')}_{sid}.pdf"
    )


# ── 3 AI Model Endpoints ─────────────────────────────────────

@app.route('/api/model/image/<int:sid>', methods=['POST'])
def model_image(sid):
    """
    Model 1 — Image Detection (EfficientNet-B3 CNN)
    ─────────────────────────────────────────────────
    Trained on: Histopathologic Cancer Detection (Kaggle)
    AUC: 0.9564

    TODO: Replace ai_engine.analyze() with your trained model
    """
    scan = db.get_scan(sid)
    if not scan: return jsonify({'error': 'Scan not found'}), 404
    try:
        result = ai_engine.analyze(os.path.join(UPLOAD_FOLDER, scan['filename']))
        db.save_result(sid, result)
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/model/clinical', methods=['POST'])
def model_clinical():
    """
    Model 2 — Clinical Prediction (METABRIC · PREDICT-style)
    ──────────────────────────────────────────────────────────
    Input fields:
        age, menopause, er, her2, ki67,
        tumour_size, grade, detected, nodes, micro, dcis

    Expected output:
        { survival_5yr, survival_10yr, risk_score, recommendation }

    TODO: Load your trained METABRIC model and run inference here
    Example:
        import joblib
        model = joblib.load('models/metabric_model.pkl')
        features = preprocess(request.get_json())
        prediction = model.predict_proba(features)
    """
    data = request.get_json()

    # ── PLACEHOLDER — replace with your real model ──────────
    return jsonify({
        'status':  'placeholder',
        'message': 'Connect your METABRIC model here',
        'received': data,
        'expected_output': {
            'survival_5yr':   '85%',
            'survival_10yr':  '72%',
            'risk_score':     0.42,
            'recommendation': 'Hormone therapy recommended'
        }
    }), 200


@app.route('/api/model/survival', methods=['POST'])
def model_survival():
    """
    Model 3 — Survival Prediction (PANCAN BRCA)
    ─────────────────────────────────────────────
    Input fields:
        pathologic_stage, pathologic_T, pathologic_N, pathologic_M,
        radiation_therapy, postoperative_rx_tx, histological_type,
        er_status, her2_status, lymph_nodes_positive

    Expected output:
        { days_predicted, recurrence_probability, survival_curve }

    TODO: Load your trained PANCAN survival model here
    """
    data = request.get_json()

    # ── PLACEHOLDER — replace with your real model ──────────
    return jsonify({
        'status':  'placeholder',
        'message': 'Connect your PANCAN survival model here',
        'received': data,
        'expected_output': {
            'days_predicted':         1825,
            'recurrence_probability': 0.23,
            'survival_curve':         []
        }
    }), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)