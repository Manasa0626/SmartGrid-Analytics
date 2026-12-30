#!/usr/bin/env python3
"""
generate_charts.py
Generates academic publication-quality charts from actual Hadoop MapReduce output files.
Reads part-r-00000 outputs from output/ directories and creates PNG figures in charts/.
"""

import os
import sys
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")

# Styling configurations for academic paper / viva demonstration
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

def plot_hourly_demand():
    """Job 1 Output: Region \t Hour \t count \t avg_mw \t min_mw \t max_mw \t total_mw"""
    file_path = os.path.join(OUTPUT_DIR, "job1_hourly_demand", "part-r-00000")
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    hours, avg_demands, min_demands, max_demands = [], [], [], []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 6:
                try:
                    hour = int(parts[1])
                    avg_d = float(parts[3])
                    min_d = float(parts[4])
                    max_d = float(parts[5])
                    hours.append(hour)
                    avg_demands.append(avg_d)
                    min_demands.append(min_d)
                    max_demands.append(max_d)
                except ValueError:
                    continue

    if not hours:
        return

    from scipy.interpolate import make_interp_spline

    # Sort by hour
    sorted_data = sorted(zip(hours, avg_demands, min_demands, max_demands))
    hours = np.array([x[0] for x in sorted_data])
    avg_demands = np.array([x[1] for x in sorted_data])
    min_demands = np.array([x[2] for x in sorted_data])
    max_demands = np.array([x[3] for x in sorted_data])

    x_smooth = np.linspace(0, 23, 300)
    spl_avg = make_interp_spline(hours, avg_demands, k=3)
    spl_min = make_interp_spline(hours, min_demands, k=3)
    spl_max = make_interp_spline(hours, max_demands, k=3)

    avg_smooth = spl_avg(x_smooth)
    min_smooth = spl_min(x_smooth)
    max_smooth = spl_max(x_smooth)

    fig, ax = plt.subplots(figsize=(12, 6.0), dpi=300)
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#fafbfc')

    ax.grid(True, linestyle='--', alpha=0.45, color='#cbd5e1', zorder=1)

    # Shaded Demand Range Band
    ax.fill_between(x_smooth, min_smooth, max_smooth, color='#3b82f6', alpha=0.18,
                    label='Historical Demand Envelope (Min – Max MW)', zorder=2)

    # Smooth Average Demand Curve
    ax.plot(x_smooth, avg_smooth, linewidth=3.2, color='#1d4ed8', label='Average Hourly Demand (MW)', zorder=4)
    ax.scatter(hours, avg_demands, color='#1d4ed8', s=44, edgecolors='white', linewidth=1.2, zorder=5)

    # Annotate peak and trough
    trough_hr = hours[np.argmin(avg_demands)]
    trough_val = np.min(avg_demands)
    ax.annotate(f"Early Morning Trough\n{trough_val:,.0f} MW ({trough_hr:02d}:00 IST)",
                xy=(trough_hr, trough_val), xytext=(trough_hr + 0.8, trough_val - 12000),
                arrowprops=dict(facecolor='#1d4ed8', shrink=0.08, width=1.4, headwidth=6, edgecolor='none'),
                fontsize=9.5, fontweight='bold', color='#1e3a8a',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='#eff6ff', edgecolor='#bfdbfe', alpha=0.95), zorder=6)

    peak_hr = hours[np.argmax(avg_demands)]
    peak_val = np.max(avg_demands)
    ax.annotate(f"Evening Peak Load\n{peak_val:,.0f} MW ({peak_hr:02d}:00 IST)",
                xy=(peak_hr, peak_val), xytext=(peak_hr - 5.5, peak_val + 6000),
                arrowprops=dict(facecolor='#b91c1c', shrink=0.08, width=1.4, headwidth=6, edgecolor='none'),
                fontsize=9.5, fontweight='bold', color='#991b1b',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='#fef2f2', edgecolor='#fecaca', alpha=0.95), zorder=6)

    ax.set_title("Diurnal Electricity Demand Profile (24-Hour National Grid Load Curve)",
                 fontsize=14.5, fontweight='bold', color='#0f172a', pad=16)
    ax.set_xlabel("Hour of the Day (00:00 – 23:00 IST)", fontsize=11.5, fontweight='600', color='#334155', labelpad=10)
    ax.set_ylabel("Electricity Demand (MW)", fontsize=11.5, fontweight='600', color='#334155', labelpad=10)

    time_labels = [f"{h:02d}:00" for h in range(24)]
    ax.set_xticks(range(0, 24, 2))
    ax.set_xticklabels([time_labels[h] for h in range(0, 24, 2)], fontsize=10, color='#334155')
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{x:,.0f} MW"))
    ax.tick_params(colors='#334155', which='both', labelsize=10)

    for spine in ax.spines.values():
        spine.set_color('#cbd5e1')
        spine.set_linewidth(1.0)

    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15),
              ncol=2, frameon=True, facecolor='#ffffff', edgecolor='#e2e8f0',
              fontsize=10.5, shadow=True, fancybox=True)

    plt.tight_layout()

    out_path = os.path.join(CHARTS_DIR, "01_hourly_demand_profile.png")
    plt.savefig(out_path, bbox_inches='tight')
    plt.close()
    print(f"Saved enhanced chart: {out_path}")

def plot_peak_demand():
    """Job 2 Output: Date \t peak_mw \t peak_time \t avg_mw \t min_mw \t count"""
    file_path = os.path.join(OUTPUT_DIR, "job2_peak_demand", "part-r-00000")
    if not os.path.exists(file_path):
        return

    dates, peaks, avgs = [], [], []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 4:
                try:
                    dates.append(parts[0])
                    peaks.append(float(parts[1]))
                    avgs.append(float(parts[3]))
                except ValueError:
                    continue

    if not dates:
        return

    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=300)
    # Downsample points for clarity if large
    step = max(1, len(dates) // 80)
    sub_dates = dates[::step]
    sub_peaks = peaks[::step]
    sub_avgs = avgs[::step]

    x = range(len(sub_dates))
    ax.plot(x, sub_peaks, color='#d62728', linewidth=2, label='Daily Peak Demand (MW)')
    ax.plot(x, sub_avgs, color='#2ca02c', linewidth=1.8, linestyle='--', label='Daily Mean Demand (MW)')

    # Annotate absolute peak
    max_idx = np.argmax(sub_peaks)
    ax.annotate(f"Peak: {sub_peaks[max_idx]:,.0f} MW\n({sub_dates[max_idx]})",
                xy=(max_idx, sub_peaks[max_idx]),
                xytext=(max_idx - 10, sub_peaks[max_idx] + 8000),
                arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=6),
                fontweight='bold', fontsize=9)

    ax.set_title("Timeline of Peak vs Mean Grid Demand (Hadoop Job 2 Output)", fontsize=14, fontweight='bold', pad=12)
    ax.set_xlabel("Date Timeline", fontsize=11, labelpad=8)
    ax.set_ylabel("Demand (MW)", fontsize=11, labelpad=8)
    ax.set_xticks(range(0, len(sub_dates), max(1, len(sub_dates)//10)))
    ax.set_xticklabels([sub_dates[i] for i in range(0, len(sub_dates), max(1, len(sub_dates)//10))], rotation=30, ha='right')
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda val, p: f"{val:,.0f}"))
    ax.legend(frameon=True, loc='upper left')
    plt.tight_layout()

    out_path = os.path.join(CHARTS_DIR, "02_daily_peak_demand_timeline.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")

def plot_renewable_generation():
    """Job 3 Output: YYYY-MM \t count \t avg_solar \t avg_wind \t avg_re \t sum_solar \t sum_wind \t re_share_pct"""
    file_path = os.path.join(OUTPUT_DIR, "job3_renewable_generation", "part-r-00000")
    if not os.path.exists(file_path):
        return

    months, solar, wind, re_shares = [], [], [], []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 8:
                try:
                    months.append(parts[0])
                    solar.append(float(parts[2]))
                    wind.append(float(parts[3]))
                    pct_str = parts[7].replace("%", "").strip()
                    re_shares.append(float(pct_str))
                except ValueError:
                    continue

    if not months:
        return

    fig, ax1 = plt.subplots(figsize=(11, 5.5), dpi=300)
    x = np.arange(len(months))
    width = 0.35

    ax1.bar(x - width/2, solar, width, label='Solar Mean (MW)', color='#ff7f0e', alpha=0.9)
    ax1.bar(x + width/2, wind, width, label='Wind Mean (MW)', color='#17becf', alpha=0.9)
    ax1.set_ylabel("Renewable Generation (MW)", fontsize=11, color='#333333')
    ax1.set_xlabel("Year-Month", fontsize=11, labelpad=8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(months, rotation=35, ha='right')
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, p: f"{v:,.0f}"))

    # Dual axis for penetration percentage
    ax2 = ax1.twinx()
    ax2.plot(x, re_shares, color='#2ca02c', marker='s', linewidth=2.2, label='Renewable Share (%)')
    ax2.set_ylabel("Renewable Share (% of Generation)", fontsize=11, color='#2ca02c')
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, p: f"{v:.1f}%"))
    ax2.grid(False)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', frameon=True)

    plt.title("Monthly Solar vs Wind Generation & Grid Share (Hadoop Job 3 Output)", fontsize=14, fontweight='bold', pad=12)
    plt.tight_layout()

    out_path = os.path.join(CHARTS_DIR, "03_monthly_renewable_share.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")

def plot_demand_vs_renewable():
    """Job 4 Output: Hour \t avg_demand \t avg_re \t net_demand \t coverage_pct \t count"""
    from scipy.interpolate import make_interp_spline

    file_path = os.path.join(OUTPUT_DIR, "job4_demand_vs_renewable", "part-r-00000")
    if not os.path.exists(file_path):
        return

    hours, demand, re_gen, net_demand, coverage = [], [], [], [], []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 5:
                try:
                    hours.append(int(parts[0]))
                    demand.append(float(parts[1]))
                    re_gen.append(float(parts[2]))
                    net_demand.append(float(parts[3]))
                    coverage.append(float(parts[4].replace("%", "").strip()))
                except ValueError:
                    continue

    if not hours:
        return

    sorted_data = sorted(zip(hours, demand, re_gen, net_demand, coverage))
    hours = np.array([x[0] for x in sorted_data])
    demand = np.array([x[1] for x in sorted_data])
    re_gen = np.array([x[2] for x in sorted_data])
    net_demand = np.array([x[3] for x in sorted_data])
    coverage = np.array([x[4] for x in sorted_data])

    # Smooth cubic spline interpolation (300 points) for curves
    x_smooth = np.linspace(0, 23, 300)
    spl_demand = make_interp_spline(hours, demand, k=3)
    spl_net = make_interp_spline(hours, net_demand, k=3)
    demand_smooth = spl_demand(x_smooth)
    net_demand_smooth = spl_net(x_smooth)

    # Standard IEEE Power Systems Two-Panel Subplot Layout
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 8.2), dpi=300, sharex=True,
        gridspec_kw={'height_ratios': [1.8, 1.2], 'hspace': 0.12}
    )
    fig.patch.set_facecolor('#ffffff')

    for ax in (ax1, ax2):
        ax.set_facecolor('#fafbfc')
        ax.grid(True, linestyle='--', alpha=0.5, color='#cbd5e1', zorder=1)
        for spine in ax.spines.values():
            spine.set_color('#cbd5e1')
            spine.set_linewidth(1.0)

    # ==========================================
    # Panel 1 (Top): Gross Demand vs Net Demand (NO enclosed fill)
    # ==========================================
    ax1.plot(
        x_smooth, demand_smooth,
        color='#1e40af', linewidth=2.8,
        label='Gross Electricity Demand (MW)',
        zorder=3
    )
    ax1.scatter(hours, demand, color='#1e40af', s=38, edgecolors='white', linewidth=1.2, zorder=4)

    ax1.plot(
        x_smooth, net_demand_smooth,
        color='#dc2626', linewidth=2.6, linestyle='--', dashes=(6, 3),
        label='Net Demand (Conventional Thermal Fleet Required)',
        zorder=3
    )
    ax1.scatter(hours, net_demand, color='#dc2626', s=38, marker='s', edgecolors='white', linewidth=1.2, zorder=4)

    # Informative Annotations for Key Grid Dynamics
    min_net_idx = np.argmin(net_demand)
    min_hr = hours[min_net_idx]
    min_val = net_demand[min_net_idx]
    ax1.annotate(
        f'Solar Belly: Lowest Net Load\n{min_val:,.0f} MW at {min_hr:02d}:00 IST',
        xy=(min_hr, min_val),
        xytext=(min_hr - 5.5, min_val - 12000),
        arrowprops=dict(facecolor='#dc2626', shrink=0.08, width=1.2, headwidth=5, edgecolor='none'),
        fontsize=9, fontweight='bold', color='#991b1b',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#ffffff', edgecolor='#f87171', alpha=0.95),
        zorder=5
    )

    ev_hr = 19
    ev_val = net_demand[ev_hr]
    ax1.annotate(
        f'Evening Peak Ramp\nThermal Required: {ev_val:,.0f} MW',
        xy=(ev_hr, ev_val),
        xytext=(ev_hr - 5.5, ev_val + 8000),
        arrowprops=dict(facecolor='#1e40af', shrink=0.08, width=1.2, headwidth=5, edgecolor='none'),
        fontsize=9, fontweight='bold', color='#1e3a8a',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#ffffff', edgecolor='#60a5fa', alpha=0.95),
        zorder=5
    )

    ax1.set_title("Hourly Grid Balance: Gross Demand vs Net Demand (The Indian Duck Curve)",
                  fontsize=13.5, fontweight='bold', color='#0f172a', pad=12)
    ax1.set_ylabel("Demand / Dispatch (MW)", fontsize=11, fontweight='600', color='#334155', labelpad=8)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, p: f"{v:,.0f} MW"))
    ax1.set_ylim(80000, 210000)
    ax1.legend(loc='upper left', frameon=True, facecolor='#ffffff', edgecolor='#e2e8f0', fontsize=10)

    # ==========================================
    # Panel 2 (Bottom): Renewable Generation Offset & Penetration %
    # ==========================================
    # Clean vertical bar chart grounded at 0 MW baseline
    bar_width = 0.65
    bars = ax2.bar(
        hours, re_gen,
        width=bar_width, color='#059669', alpha=0.82, edgecolor='#047857', linewidth=0.8,
        label='Renewable Offset (Solar + Wind) [MW]',
        zorder=2
    )
    ax2.set_ylabel("Renewable Generation (MW)", fontsize=10.5, fontweight='600', color='#065f46', labelpad=8)
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, p: f"{v:,.0f} MW"))
    ax2.set_ylim(0, 95000)

    # Secondary axis for Renewable Share / Penetration %
    ax2_twin = ax2.twinx()
    ax2_twin.plot(
        hours, coverage,
        color='#d97706', linewidth=2.2, marker='D', markersize=4.5,
        label='Renewable Penetration (% of Gross)',
        zorder=4
    )
    ax2_twin.set_ylabel("Renewable Penetration (%)", fontsize=10.5, fontweight='600', color='#b45309', labelpad=8)
    ax2_twin.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, p: f"{v:.0f}%"))
    ax2_twin.set_ylim(0, 50)
    ax2_twin.grid(False)

    # Combined legend for Panel 2
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_twin.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc='upper left', frameon=True, facecolor='#ffffff', edgecolor='#e2e8f0', fontsize=9.5)

    # Shared X-axis formatting
    time_labels = [f"{h:02d}:00" for h in range(24)]
    ax2.set_xticks(range(0, 24, 2))
    ax2.set_xticklabels([time_labels[h] for h in range(0, 24, 2)], fontsize=10, color='#334155')
    ax2.set_xlabel("Hour of the Day (00:00 – 23:00 IST)", fontsize=11, fontweight='600', color='#334155', labelpad=8)
    ax2.set_xlim(-0.8, 23.8)

    plt.tight_layout()

    out_path = os.path.join(CHARTS_DIR, "04_demand_vs_renewable_balance.png")
    plt.savefig(out_path, bbox_inches='tight')
    plt.close()
    print(f"Saved enhanced chart: {out_path}")

def plot_monthly_trends():
    """Job 5 Output: YYYY-MM \t count \t avg_demand \t peak_demand \t min_demand \t total_solar \t total_wind \t total_demand"""
    file_path = os.path.join(OUTPUT_DIR, "job5_monthly_trends", "part-r-00000")
    if not os.path.exists(file_path):
        return

    months, avg_d, peak_d, min_d = [], [], [], []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 8:
                try:
                    months.append(parts[0])
                    avg_d.append(float(parts[2]))
                    peak_d.append(float(parts[3]))
                    min_d.append(float(parts[4]))
                except ValueError:
                    continue

    if not months:
        return

    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
    x = range(len(months))

    ax.plot(x, peak_d, marker='^', color='#d62728', linewidth=2, label='Monthly Peak Demand (MW)')
    ax.plot(x, avg_d, marker='o', color='#1f77b4', linewidth=2.2, label='Monthly Average Demand (MW)')
    ax.plot(x, min_d, marker='v', color='#2ca02c', linewidth=1.8, linestyle=':', label='Monthly Minimum Demand (MW)')
    ax.fill_between(x, min_d, peak_d, color='#1f77b4', alpha=0.1)

    ax.set_title("Multi-Year Monthly Electricity Demand Trends (Hadoop Job 5 Output)", fontsize=14, fontweight='bold', pad=12)
    ax.set_xlabel("Year-Month", fontsize=11, labelpad=8)
    ax.set_ylabel("Power Demand (MW)", fontsize=11, labelpad=8)
    ax.set_xticks(x)
    ax.set_xticklabels(months, rotation=35, ha='right')
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, p: f"{v:,.0f}"))
    ax.legend(frameon=True, loc='upper left')
    plt.tight_layout()

    out_path = os.path.join(CHARTS_DIR, "05_monthly_demand_growth_trends.png")
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")

def main():
    os.makedirs(CHARTS_DIR, exist_ok=True)
    print("Generating academic visual charts from actual MapReduce outputs...")
    plot_hourly_demand()
    plot_peak_demand()
    plot_renewable_generation()
    plot_demand_vs_renewable()
    plot_monthly_trends()
    print("All charts generated successfully in:", CHARTS_DIR)

if __name__ == "__main__":
    main()
