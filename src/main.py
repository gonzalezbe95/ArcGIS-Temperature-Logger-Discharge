from arcgis.gis import GIS
from arcgis.features import FeatureLayer
import requests
from datetime import datetime, timedelta
import os

# -----------------------------
# Connect to ArcGIS Online
# -----------------------------
arcgis_username = os.getenv("ARCGIS_USERNAME")
arcgis_password = os.getenv("ARCGIS_PASSWORD")
arcgis_url = os.getenv("ARCGIS_URL", "https://www.arcgis.com")

gis = GIS(arcgis_url, arcgis_username, arcgis_password)

# Feature layer URL
layer_url = os.getenv("FEATURE_LAYER_URL")
layer = FeatureLayer(layer_url)

# Parameters
days_back = int(os.getenv("DAYS_BACK", 2))  # default: 2 days
date_threshold = datetime.utcnow() - timedelta(days=days_back)
date_threshold_str = date_threshold.strftime("%Y-%m-%d %H:%M:%S")

# USGS discharge URL (latest value)
usgs_url = os.getenv(
    "USGS_URL",
    "https://waterservices.usgs.gov/nwis/iv/?sites=12092000&parameterCd=00060&format=json"
)

# -----------------------------
# Fetch discharge value from USGS
# -----------------------------
def fetch_discharge():
    try:
        r = requests.get(usgs_url)
        r.raise_for_status()
        data = r.json()
        discharge_val = float(data['value']['timeSeries'][0]['values'][0]['value'][0]['value'])
        return discharge_val
    except Exception as e:
        print(f"Error fetching discharge data: {e}")
        return None

# -----------------------------
# Update Deployed_Date_Discharge for new features only
# -----------------------------
def update_new_features(discharge_value):
    where_new = (
        "Deployed_Date_Discharge IS NULL "
        "AND Stream_Discharge_ID = 'Puyallup River' "
        f"AND DeployDate >= date '{date_threshold_str}'"
    )
    features_new = layer.query(
        where=where_new,
        out_fields="GlobalID, Stream_Discharge_ID, DeployDate"
    ).features

    print(f"Found {len(features_new)} new features to update Deployed_Date_Discharge.")

    updates = []
    for feat in features_new:
        feat.attributes['Deployed_Date_Discharge'] = discharge_value
        updates.append(feat)

    if updates:
        result = layer.edit_features(updates=updates)
        print(f"✅ Updated {len(updates)} new features' Deployed_Date_Discharge.")
        print("Update result:", result)
    else:
        print("No new features updated.")

# -----------------------------
# Update Last_Inspection_Discharge for existing features
# -----------------------------
def update_existing_features(discharge_value):
    where_existing = (
        "Stream_Discharge_ID = 'Puyallup River' "
        "AND LastInspection IS NOT NULL "
        "AND Deployed_Date_Discharge IS NOT NULL"
    )
    features_existing = layer.query(
        where=where_existing,
        out_fields="GlobalID, Stream_Discharge_ID, LastInspection, Last_Inspection_Discharge"
    ).features

    print(f"Found {len(features_existing)} existing features to update Last_Inspection_Discharge.")

    updates = []
    for feat in features_existing:
        last_inspection_value = feat.attributes['LastInspection']

        if last_inspection_value is None:
            continue

        if isinstance(last_inspection_value, datetime):
            last_inspection_obj = last_inspection_value
        elif isinstance(last_inspection_value, (int, float)):
            last_inspection_obj = datetime.utcfromtimestamp(last_inspection_value / 1000)
        else:
            last_inspection_obj = datetime.strptime(str(last_inspection_value)[:10], "%Y-%m-%d")

        feat.attributes['Last_Inspection_Discharge'] = discharge_value
        updates.append(feat)

    if updates:
        result = layer.edit_features(updates=updates)
        print(f"✅ Updated {len(updates)} existing features' Last_Inspection_Discharge.")
        print("Update result:", result)
    else:
        print("No existing features updated.")

# -----------------------------
# Main execution
# -----------------------------
def main():
    discharge_value = fetch_discharge()
    if discharge_value is None:
        print("Failed to retrieve discharge data, aborting update.")
        return

    update_new_features(discharge_value)
    update_existing_features(discharge_value)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        with open("../../task_error_log.txt", "w") as f:
            import traceback
            traceback.print_exc(file=f)
        print(f"Script crashed: {e}")
        import sys
        sys.exit(246)
