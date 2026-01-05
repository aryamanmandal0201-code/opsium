#!/usr/bin/env python
"""
Run Script for FedEx Tricolor Optimization Pipeline

This script runs both segments in sequence:
1. Segment 1: Demand Forecasting
2. Segment 2: Capacity Optimization

Usage:
    python run_pipeline.py
"""

import subprocess
import sys
import os

def run_segment(segment_num, script_name):
    """Run a segment script and return success status."""
    script_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        f"SEGMENT_{segment_num}",
        f"SEGMENT_{segment_num}",
        script_name
    )
    
    print(f"\n{'='*80}")
    print(f"RUNNING SEGMENT {segment_num}")
    print(f"{'='*80}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            check=True,
            cwd=os.path.dirname(script_path)
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running Segment {segment_num}: {e}")
        return False
    except FileNotFoundError:
        print(f"Script not found: {script_path}")
        return False

def main():
    """Run the complete optimization pipeline."""
    print("="*80)
    print("FEDEX TRICOLOR AI OPTIMIZATION PIPELINE")
    print("="*80)
    
    # Run Segment 1: Demand Forecasting
    if not run_segment(1, "segment1_demand_forecasting.py"):
        print("\nSegment 1 failed. Aborting pipeline.")
        sys.exit(1)
    
    # Run Segment 2: Capacity Optimization
    if not run_segment(2, "segment2_capacity_optimization.py"):
        print("\nSegment 2 failed.")
        sys.exit(1)
    
    print("\n" + "="*80)
    print("PIPELINE COMPLETE")
    print("="*80)
    print("\nAll outputs have been generated successfully!")
    print("\nOutput locations:")
    print("  Segment 1: SEGMENT_1/SEGMENT_1/")
    print("  Segment 2: SEGMENT_2/SEGMENT_2/")

if __name__ == "__main__":
    main()
