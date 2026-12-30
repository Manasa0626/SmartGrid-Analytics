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
 * Job 5: Monthly Demand Trends and Renewable Growth Analysis.
 * Generates monthly aggregate summaries (Average, Peak, Min, Solar, Wind, and Total Demand) for trend charting.
 */
public class MonthlyTrendAnalysis {

    public static class MonthlyMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text outKey = new Text();
        private final Text outVal = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            RecordParser parser = new RecordParser(value.toString());
            if (parser.isValid) {
                // Key: YYYY-MM
                outKey.set(String.format("%04d-%02d", parser.year, parser.month));
                // Value: demand \t solar \t wind \t totalGen
                outVal.set(parser.demandMw + "\t" + parser.solarMw + "\t" + parser.windMw + "\t" + parser.totalGenMw);
                context.write(outKey, outVal);
            }
        }
    }

    public static class MonthlyReducer extends Reducer<Text, Text, Text, Text> {
        private final Text resultVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            long count = 0;
            double sumDemand = 0.0;
            double peakDemand = Double.MIN_VALUE;
            double minDemand = Double.MAX_VALUE;
            double sumSolar = 0.0;
            double sumWind = 0.0;

            for (Text val : values) {
                String[] parts = val.toString().split("\t");
                if (parts.length >= 4) {
                    try {
                        double d = Double.parseDouble(parts[0]);
                        double s = Double.parseDouble(parts[1]);
                        double w = Double.parseDouble(parts[2]);

                        sumDemand += d;
                        sumSolar += s;
                        sumWind += w;
                        count++;

                        if (d > peakDemand) {
                            peakDemand = d;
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
                // Output: count \t avg_demand \t peak_demand \t min_demand \t total_solar \t total_wind \t total_demand
                String out = String.format("%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f",
                        count, avgDemand, peakDemand, minDemand, sumSolar, sumWind, sumDemand);
                resultVal.set(out);
                context.write(key, resultVal);
            }
        }
    }

    public static boolean runJob(Configuration conf, String inputPath, String outputPath) throws Exception {
        Job job = Job.getInstance(conf, "SmartGrid - Job 5: Monthly Trend Analysis");
        job.setJarByClass(MonthlyTrendAnalysis.class);

        job.setMapperClass(MonthlyMapper.class);
        job.setReducerClass(MonthlyReducer.class);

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
            System.err.println("Usage: MonthlyTrendAnalysis <input_path> <output_path>");
            System.exit(1);
        }
        Configuration conf = new Configuration();
        boolean success = runJob(conf, args[0], args[1]);
        System.exit(success ? 0 : 1);
    }
}
