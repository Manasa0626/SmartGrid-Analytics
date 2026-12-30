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
 * Job 2: Peak Electricity Demand Analysis.
 * Identifies daily peak-demand periods, exact timestamps of occurrences, and daily metrics.
 */
public class PeakDemandAnalysis {

    public static class PeakMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text outKey = new Text();
        private final Text outVal = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            RecordParser parser = new RecordParser(value.toString());
            if (parser.isValid) {
                // Key: YYYY-MM-DD
                String dateKey = String.format("%04d-%02d-%02d", parser.year, parser.month, parser.day);
                outKey.set(dateKey);
                // Value: demandMw \t timestamp
                outVal.set(parser.demandMw + "\t" + parser.timestamp);
                context.write(outKey, outVal);
            }
        }
    }

    public static class PeakReducer extends Reducer<Text, Text, Text, Text> {
        private final Text resultVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            double peakDemand = Double.MIN_VALUE;
            double minDemand = Double.MAX_VALUE;
            String peakTimestamp = "N/A";
            double sumDemand = 0.0;
            long count = 0;

            for (Text val : values) {
                String[] parts = val.toString().split("\t");
                if (parts.length >= 2) {
                    try {
                        double d = Double.parseDouble(parts[0]);
                        String ts = parts[1];
                        sumDemand += d;
                        count++;
                        if (d > peakDemand) {
                            peakDemand = d;
                            peakTimestamp = ts;
                        }
                        if (d < minDemand) {
                            minDemand = d;
                        }
                    } catch (NumberFormatException ignored) {
                    }
                }
            }

            if (count > 0) {
                double avgDemand = sumDemand / count;
                // Output: peak_mw \t peak_time \t avg_mw \t min_mw \t count
                String out = String.format("%.2f\t%s\t%.2f\t%.2f\t%d", peakDemand, peakTimestamp, avgDemand, minDemand, count);
                resultVal.set(out);
                context.write(key, resultVal);
            }
        }
    }

    public static boolean runJob(Configuration conf, String inputPath, String outputPath) throws Exception {
        Job job = Job.getInstance(conf, "SmartGrid - Job 2: Peak Demand Analysis");
        job.setJarByClass(PeakDemandAnalysis.class);

        job.setMapperClass(PeakMapper.class);
        job.setReducerClass(PeakReducer.class);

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
            System.err.println("Usage: PeakDemandAnalysis <input_path> <output_path>");
            System.exit(1);
        }
        Configuration conf = new Configuration();
        boolean success = runJob(conf, args[0], args[1]);
        System.exit(success ? 0 : 1);
    }
}
