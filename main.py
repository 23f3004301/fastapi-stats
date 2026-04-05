from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd

app = FastAPI()

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load CSV once at startup
df = pd.read_csv("q-fastapi-timeseries-cache.csv")

# Convert timestamp column to datetime
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Simple cache dictionary
cache = {}


@app.get("/stats")
def get_stats(
    location: str = Query(default=None),
    sensor: str = Query(default=None),
    start_date: str = Query(default=None),
    end_date: str = Query(default=None),
):
    # Create cache key
    cache_key = f"{location}-{sensor}-{start_date}-{end_date}"

    # Return cached result if exists
    if cache_key in cache:
        return JSONResponse(
            content=cache[cache_key],
            headers={"X-Cache": "HIT"}
        )

    # Start with full dataframe
    filtered_df = df.copy()

    # Apply filters if provided
    if location:
        filtered_df = filtered_df[filtered_df["location"] == location]

    if sensor:
        filtered_df = filtered_df[filtered_df["sensor"] == sensor]

    if start_date:
        start_dt = pd.to_datetime(start_date)
        filtered_df = filtered_df[filtered_df["timestamp"] >= start_dt]

    if end_date:
        end_dt = pd.to_datetime(end_date)
        filtered_df = filtered_df[filtered_df["timestamp"] <= end_dt]

    # Calculate stats
    if filtered_df.empty:
        stats = {
            "stats": {
                "count": 0,
                "avg": 0,
                "min": 0,
                "max": 0
            }
        }
    else:
        stats = {
            "stats": {
                "count": int(filtered_df["value"].count()),
                "avg": float(filtered_df["value"].mean()),
                "min": float(filtered_df["value"].min()),
                "max": float(filtered_df["value"].max())
            }
        }

    # Store in cache
    cache[cache_key] = stats

    return JSONResponse(
        content=stats,
        headers={"X-Cache": "MISS"}
    )
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd

app = FastAPI()

# FIXED CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load CSV once
df = pd.read_csv("q-fastapi-timeseries-cache.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])

cache = {}

@app.get("/stats")
def get_stats(
    location: str = Query(default=None),
    sensor: str = Query(default=None),
    start_date: str = Query(default=None),
    end_date: str = Query(default=None),
):
    cache_key = f"{location}-{sensor}-{start_date}-{end_date}"

    if cache_key in cache:
        return JSONResponse(
            content=cache[cache_key],
            headers={"X-Cache": "HIT"}
        )

    filtered_df = df.copy()

    if location:
        filtered_df = filtered_df[filtered_df["location"] == location]

    if sensor:
        filtered_df = filtered_df[filtered_df["sensor"] == sensor]

    if start_date:
        filtered_df = filtered_df[filtered_df["timestamp"] >= pd.to_datetime(start_date)]

    if end_date:
        filtered_df = filtered_df[filtered_df["timestamp"] <= pd.to_datetime(end_date)]

    if filtered_df.empty:
        result = {
            "stats": {
                "count": 0,
                "avg": 0,
                "min": 0,
                "max": 0
            }
        }
    else:
        result = {
            "stats": {
                "count": int(filtered_df["value"].count()),
                "avg": float(filtered_df["value"].mean()),
                "min": float(filtered_df["value"].min()),
                "max": float(filtered_df["value"].max())
            }
        }

    cache[cache_key] = result

    return JSONResponse(
        content=result,
        headers={"X-Cache": "MISS"}
    )
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd

app = FastAPI()

# Very permissive CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Cache"],
)

# Load CSV once
df = pd.read_csv("q-fastapi-timeseries-cache.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Simple in-memory cache
cache = {}

# Optional root route so browser doesn't get confused
@app.get("/")
def root():
    return {"message": "FastAPI IoT Sensor Analytics API is running"}

# Optional favicon route so 404 doesn't annoy some clients
@app.get("/favicon.ico")
def favicon():
    return JSONResponse(content={}, status_code=204)

@app.get("/stats")
def get_stats(
    location: str = Query(default=None),
    sensor: str = Query(default=None),
    start_date: str = Query(default=None),
    end_date: str = Query(default=None),
):
    cache_key = f"{location}-{sensor}-{start_date}-{end_date}"

    # Return cached result
    if cache_key in cache:
        return JSONResponse(
            content=cache[cache_key],
            headers={"X-Cache": "HIT"}
        )

    filtered_df = df.copy()

    if location:
        filtered_df = filtered_df[filtered_df["location"] == location]

    if sensor:
        filtered_df = filtered_df[filtered_df["sensor"] == sensor]

    if start_date:
        filtered_df = filtered_df[filtered_df["timestamp"] >= pd.to_datetime(start_date)]

    if end_date:
        filtered_df = filtered_df[filtered_df["timestamp"] <= pd.to_datetime(end_date)]

    if filtered_df.empty:
        result = {
            "stats": {
                "count": 0,
                "avg": 0,
                "min": 0,
                "max": 0
            }
        }
    else:
        result = {
            "stats": {
                "count": int(filtered_df["value"].count()),
                "avg": float(filtered_df["value"].mean()),
                "min": float(filtered_df["value"].min()),
                "max": float(filtered_df["value"].max())
            }
        }

    cache[cache_key] = result

    return JSONResponse(
        content=result,
        headers={"X-Cache": "MISS"}
    )
