package com.smartgrid;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;

/**
 * SmartGridDriver is the master CLI controller for executing SmartGrid MapReduce analytics.
 * Supports running all 5 jobs sequentially or executing individual analytics jobs.
 */
public class SmartGridDriver {

    public static void main(String[] args) throws Exception {
        if (args.length < 3) {
            printUsage();
            System.exit(1);
        }

        String jobType = args[0].toLowerCase();
        String inputPath = args[1];
        String outputBase = args[2];

        Configuration conf = new Configuration();
        FileSystem fs = FileSystem.get(conf);

        System.out.println("===============================================================");
        System.out.println("  SMARTGRID ANALYTICS — HADOOP MAPREDUCE SUITE");
        System.out.println("  Job Mode:    " + jobType);
        System.out.println("  Input Path:  " + inputPath);
        System.out.println("  Output Base: " + outputBase);
        System.out.println("===============================================================\n");

        boolean allSuccess = true;

        if (jobType.equals("all") || jobType.equals("job1") || jobType.equals("hourly")) {
            String out1 = outputBase + "/job1_hourly_demand";
            fs.delete(new Path(out1), true);
            System.out.println(">>> Running Job 1: Regional & Hourly Demand Analysis...");
            long t0 = System.currentTimeMillis();
            boolean ok = HourlyDemandAnalysis.runJob(conf, inputPath, out1);
            System.out.printf(">>> Job 1 %s in %.2fs\n\n", (ok ? "PASSED" : "FAILED"), (System.currentTimeMillis() - t0) / 1000.0);
            allSuccess &= ok;
        }

        if (jobType.equals("all") || jobType.equals("job2") || jobType.equals("peak")) {
            String out2 = outputBase + "/job2_peak_demand";
            fs.delete(new Path(out2), true);
            System.out.println(">>> Running Job 2: Peak Demand Analysis...");
            long t0 = System.currentTimeMillis();
            boolean ok = PeakDemandAnalysis.runJob(conf, inputPath, out2);
            System.out.printf(">>> Job 2 %s in %.2fs\n\n", (ok ? "PASSED" : "FAILED"), (System.currentTimeMillis() - t0) / 1000.0);
            allSuccess &= ok;
        }

        if (jobType.equals("all") || jobType.equals("job3") || jobType.equals("renewable")) {
            String out3 = outputBase + "/job3_renewable_generation";
            fs.delete(new Path(out3), true);
            System.out.println(">>> Running Job 3: Renewable Generation Analysis...");
            long t0 = System.currentTimeMillis();
            boolean ok = RenewableGenerationAnalysis.runJob(conf, inputPath, out3);
            System.out.printf(">>> Job 3 %s in %.2fs\n\n", (ok ? "PASSED" : "FAILED"), (System.currentTimeMillis() - t0) / 1000.0);
            allSuccess &= ok;
        }

        if (jobType.equals("all") || jobType.equals("job4") || jobType.equals("balance")) {
            String out4 = outputBase + "/job4_demand_vs_renewable";
            fs.delete(new Path(out4), true);
            System.out.println(">>> Running Job 4: Demand vs Renewable Generation Balance...");
            long t0 = System.currentTimeMillis();
            boolean ok = DemandVsRenewableAnalysis.runJob(conf, inputPath, out4);
            System.out.printf(">>> Job 4 %s in %.2fs\n\n", (ok ? "PASSED" : "FAILED"), (System.currentTimeMillis() - t0) / 1000.0);
            allSuccess &= ok;
        }

        if (jobType.equals("all") || jobType.equals("job5") || jobType.equals("monthly")) {
            String out5 = outputBase + "/job5_monthly_trends";
            fs.delete(new Path(out5), true);
            System.out.println(">>> Running Job 5: Monthly Demand and Generation Trends...");
            long t0 = System.currentTimeMillis();
            boolean ok = MonthlyTrendAnalysis.runJob(conf, inputPath, out5);
            System.out.printf(">>> Job 5 %s in %.2fs\n\n", (ok ? "PASSED" : "FAILED"), (System.currentTimeMillis() - t0) / 1000.0);
            allSuccess &= ok;
        }

        System.out.println("===============================================================");
        System.out.printf("  OVERALL EXECUTION STATUS: %s\n", (allSuccess ? "ALL JOBS SUCCESSFUL" : "ONE OR MORE JOBS FAILED"));
        System.out.println("===============================================================");

        System.exit(allSuccess ? 0 : 1);
    }

    private static void printUsage() {
        System.err.println("Usage: hadoop jar smartgrid-analytics-1.0.0.jar <jobType> <inputPath> <outputBasePath>");
        System.err.println("  jobType options:");
        System.err.println("    all       - Execute all 5 MapReduce analytics sequentially");
        System.err.println("    job1      - Hourly and Regional Demand Analysis");
        System.err.println("    job2      - Daily and Monthly Peak Demand Analysis");
        System.err.println("    job3      - Renewable Generation (Solar & Wind) Analysis");
        System.err.println("    job4      - Demand vs Renewable Generation Balance");
        System.err.println("    job5      - Monthly Demand Trends Analysis");
    }
}
