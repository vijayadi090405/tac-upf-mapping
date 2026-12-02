from flask import Flask, render_template, jsonify
import mysql.connector
import json
import os
from dotenv import load_dotenv
from math import radians, sin, cos, sqrt, atan2

load_dotenv()

app = Flask(__name__)

def get_connection(db='geo_db'):
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=db
    )

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/data')
def get_data():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sap WHERE latitude != 0 AND longitude != 0")
    sap_data = cursor.fetchall()
    cursor.execute("SELECT * FROM upf WHERE latitude != 0 AND longitude != 0")
    upf_data = cursor.fetchall()
    conn.close()
    return jsonify({'sap': sap_data, 'upf': upf_data})

@app.route('/state-data')
def get_state_boundaries():
    with open(os.path.join('static', 'state_boundaries.json'), encoding='utf-8') as f:
        geojson_data = json.load(f)
    return jsonify(geojson_data)

@app.route('/get_faulty_saps')
def get_faulty_saps():
    conn = get_connection(db='sap_fault')
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM faulty_saps")
    result = cursor.fetchall()
    conn.close()
    return jsonify(result)

@app.route('/faulty_diff_range')
def faulty_diff_range():
    conn = get_connection(db='sap_fault')
    cursor = conn.cursor()
    cursor.execute("SELECT MIN(difference_distance), MAX(difference_distance) FROM faulty_saps")
    result = cursor.fetchone()
    conn.close()
    return jsonify({'min': round(result[0] or 0, 2), 'max': round(result[1] or 0, 2)})

def detect_and_store_faulty():
    geo_conn = get_connection()
    geo_cursor = geo_conn.cursor(dictionary=True)
    geo_cursor.execute("SELECT sap_id, latitude, longitude, upf_name, circle, tac_5g FROM sap WHERE latitude != 0 AND longitude != 0")
    saps = geo_cursor.fetchall()
    geo_cursor.execute("SELECT upf_name, latitude, longitude, circle FROM upf WHERE latitude != 0 AND longitude != 0")
    upfs = geo_cursor.fetchall()
    geo_conn.close()

    upf_map = {u['upf_name']: u for u in upfs}
    faulty = []

    for sap in saps:
        lat1, lon1 = sap['latitude'], sap['longitude']
        current_upf = upf_map.get(sap['upf_name'])

        if not current_upf:
            continue

        best_upf = min(upfs, key=lambda upf: haversine(lat1, lon1, upf['latitude'], upf['longitude']))

        if best_upf['upf_name'] == sap['upf_name']:
            continue

        reason = None
        if sap['circle'] != current_upf['circle']:
            reason = "UPF outside state boundary"
        elif best_upf['circle'] == sap['circle']:
            reason = "Better UPF available in same state"

        if reason:
            dist_current = round(haversine(lat1, lon1, current_upf['latitude'], current_upf['longitude']), 2)
            dist_suggested = round(haversine(lat1, lon1, best_upf['latitude'], best_upf['longitude']), 2)
            diff = round(dist_current - dist_suggested, 2)

            faulty.append((
                sap['sap_id'],
                lat1,
                lon1,
                sap['upf_name'],
                best_upf['upf_name'],
                reason,
                sap['circle'],
                sap['tac_5g'],
                dist_current,
                dist_suggested,
                diff
            ))

    if faulty:
        fault_conn = get_connection(db='sap_fault')
        fault_cursor = fault_conn.cursor()
        fault_cursor.execute("DELETE FROM faulty_saps")
        fault_cursor.executemany("""
            INSERT INTO faulty_saps 
            (sap_id, sap_lat, sap_lng, current_upf, suggested_upf, reason, circle, tac_5g, 
            current_upf_distance, suggested_upf_distance, difference_distance)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, faulty)
        fault_conn.commit()
        fault_conn.close()

# Database access is opt-in at startup so the public UI can load without private data.
if os.getenv('RUN_FAULT_DETECTION', '0') == '1':
    try:
        with app.app_context():
            detect_and_store_faulty()
    except mysql.connector.Error as exc:
        app.logger.warning('Fault detection skipped; configure authorised MySQL databases: %s', exc)

if __name__ == '__main__':
    app.run(debug=True)
