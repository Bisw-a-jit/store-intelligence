# DESIGN.md — Store Intelligence System

## System Overview

This system processes raw CCTV footage from a Purplle retail store to generate
real-time intelligence about customer behavior, zone footfall, dwell times, and
anomalies. The pipeline runs from raw MP4 video files to a live dashboard and
REST API in a fully automated way.

---

## Architecture Design

### Pipeline Stages