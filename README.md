# ArcGIS Temperature Logger Discharge Updater

This project automates updating discharge values for ArcGIS feature layers using **ArcGIS Online** and **USGS water data**.

## Features
- Connects to ArcGIS Online securely using environment variables.
- Fetches live discharge values from the USGS API.
- Updates:
  - `Deployed_Date_Discharge` for new features.
  - `Last_Inspection_Discharge` for existing features.
- Logs errors to `task_error_log.txt` if failures occur.

## Setup

1. Clone this repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/ArcGIS-Temperature-Logger-Discharge.git
   cd ArcGIS-Temperature-Logger-Discharge
