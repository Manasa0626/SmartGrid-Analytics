package com.smartgrid;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

import java.io.IOException;

/**
 * Job 4: Demand vs Renewable Generation Balance.
 * Evaluates net load (Demand minus Renewables) and renewable coverage across the 24-hour diurnal cycle.
 */
public class DemandVsRenewableAnalysis {

    public static class BalanceMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text outKey = new Text();
        private final Text outVal = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            RecordParser parser = new RecordParser(value.toString());
            if (parser.isValid) {
                // Key: Hour of day (00 to 23)
                outKey.set(String.format("%02d", parser.hour));
                double reMw = parser.solarMw + parser.windMw;
                // Value: demandMw \t renewableMw
                outVal.set(parser.demandMw + "\t" + reMw);
                context.write(outKey, outVal);
            }
        }
    }

    public static class BalanceReducer extends Reducer<Text, Text, Text, Text> {
        private final Text resultVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            long count = 0;
            double sumDemand = 0.0;
            double sumRenewable = 0.0;

            for (Text val : values) {
                String[] parts = val.toString().split("\t");
                if (parts.length >= 2) {
                    try {
                        double d = Double.parseDouble(parts[0]);
                        double re = Double.parseDouble(parts[1]);
                        sumDemand += d;
                        sumRenewable += re;
                        count++;
                    } catch (NumberFormatException ignored) {
                    }
                }
            }

            if (count > 0) {
                double avgDemand = sumDemand / count;
                double avgRenewable = sumRenewable / count;
                double netDemand = avgDemand - avgRenewable; // Conventional thermal/hydro dispatch required
                double coveragePct = (avgDemand > 0.0) ? (avgRenewable / avgDemand) * 100.0 : 0.0;

                // Output: avg_demand_mw \t avg_re_mw \t net_demand_mw \t coverage_pct \t count
                String out = String.format("%.2f\t%.2f\t%.2f\t%.2f%%\t%d",
                        avgDemand, avgRenewable, netDemand, coveragePct, count);
                resultVal.set(out);
                context.write(key, resultVal);
            }
        }
    }

    public static boolean runJob(Configuration conf, String inputPath, String outputPath) throws Exception {
        Job job = Job.getInstance(conf, "SmartGrid - Job 4: Demand vs Renewable Generation");
        job.setJarByClass(DemandVsRenewableAnalysis.class);

        job.setMapperClass(BalanceMapper.class);
        job.setReducerClass(BalanceReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(Text.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(job, new Path(inputPath));
        FileOutputFormat.setOutputPath(job, new Path(outputPath));

        return job.waitForCompletion(true);
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("Usage: DemandVsRenewableAnalysis <input_path> <output_path>");
            System.exit(1);
        }
        Configuration conf = new Configuration();
        boolean success = runJob(conf, args[0], args[1]);
        System.exit(success ? 0 : 1);
    }
}
