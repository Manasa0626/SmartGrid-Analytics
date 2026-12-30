package com.smartgrid;

/**
 * RecordParser parses and validates CSV records for SmartGrid analytics.
 * Robustly handles headers, nulls, missing columns, and bad number formats.
 */
public class RecordParser {

    public String timestamp;
    public int year;
    public int month;
    public int day;
    public int hour;
    public int minute;
    public String region;
    public double demandMw;
    public double solarMw;
    public double windMw;
    public double hydroMw;
    public double thermalMw;
    public double nuclearMw;
    public double totalGenMw;
    public boolean isValid;

    public RecordParser(String line) {
        this.isValid = false;
        if (line == null) {
            return;
        }

        String trimmed = line.trim();
        if (trimmed.isEmpty() || trimmed.startsWith("timestamp") || trimmed.startsWith("#")) {
            // Header or comment line
            return;
        }

        // Comma-separated split (avoid empty token drops)
        String[] tokens = trimmed.split(",", -1);
        if (tokens.length < 14) {
            return;
        }

        try {
            this.timestamp = tokens[0].trim();
            this.year = Integer.parseInt(tokens[1].trim());
            this.month = Integer.parseInt(tokens[2].trim());
            this.day = Integer.parseInt(tokens[3].trim());
            this.hour = Integer.parseInt(tokens[4].trim());
            this.minute = Integer.parseInt(tokens[5].trim());
            this.region = tokens[6].trim().isEmpty() ? "Unknown_Region" : tokens[6].trim();
            this.demandMw = parseDoubleSafe(tokens[7].trim());
            this.solarMw = Math.max(0.0, parseDoubleSafe(tokens[8].trim()));
            this.windMw = Math.max(0.0, parseDoubleSafe(tokens[9].trim()));
            this.hydroMw = Math.max(0.0, parseDoubleSafe(tokens[10].trim()));
            this.thermalMw = Math.max(0.0, parseDoubleSafe(tokens[11].trim()));
            this.nuclearMw = Math.max(0.0, parseDoubleSafe(tokens[12].trim()));
            this.totalGenMw = Math.max(0.0, parseDoubleSafe(tokens[13].trim()));

            // Valid records must have realistic positive demand
            if (this.demandMw > 0.0) {
                this.isValid = true;
            }
        } catch (Exception e) {
            this.isValid = false;
        }
    }

    private double parseDoubleSafe(String val) {
        if (val == null || val.isEmpty() || val.equalsIgnoreCase("NaN") || val.equalsIgnoreCase("null") || val.equalsIgnoreCase("#N/A")) {
            return 0.0;
        }
        try {
            return Double.parseDouble(val);
        } catch (NumberFormatException e) {
            return 0.0;
        }
    }
}
