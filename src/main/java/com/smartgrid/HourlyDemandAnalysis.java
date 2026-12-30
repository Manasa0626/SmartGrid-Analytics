package com.smartgrid;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.DoubleWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

import java.io.IOException;

/**
 * Job 1: Regional and Hourly Electricity Demand Analysis.
 * Calculates demand profile metrics (Average, Min, Max, Count, Sum) by Region and Hour of Day.
 */
public class HourlyDemandAnalysis {

    public static class HourlyMapper extends Mapper<LongWritable, Text, Text, DoubleWritable> {
        private final Text outKey = new Text();
        private final DoubleWritable outVal = new DoubleWritable();

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            RecordParser parser = new RecordParser(value.toString());
            if (parser.isValid) {
                // Key: Region \t Hour (00 to 23)
                outKey.set(parser.region + "\t" + String.format("%02d", parser.hour));
                outVal.set(parser.demandMw);
                context.write(outKey, outVal);
            }
        }
    }

    public static class HourlyReducer extends Reducer<Text, DoubleWritable, Text, Text> {
        private final Text resultVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<DoubleWritable> values, Context context) throws IOException, InterruptedException {
            long count = 0;
            double sum = 0.0;
            double min = Double.MAX_VALUE;
            double max = Double.MIN_VALUE;

            for (DoubleWritable val : values) {
                double d = val.get();
                sum += d;
                count++;
                if (d < min) {
                    min = d;
                }
                if (d > max) {
                    max = d;
                }
            }

            if (count > 0) {
                double avg = sum / count;
                // Output format: count \t avg_mw \t min_mw \t max_mw \t total_mw
                String out = String.format("%d\t%.2f\t%.2f\t%.2f\t%.2f", count, avg, min, max, sum);
                resultVal.set(out);
                context.write(key, resultVal);
            }
        }
    }

    public static boolean runJob(Configuration conf, String inputPath, String outputPath) throws Exception {
        Job job = Job.getInstance(conf, "SmartGrid - Job 1: Hourly Demand Analysis");
        job.setJarByClass(HourlyDemandAnalysis.class);

        job.setMapperClass(HourlyMapper.class);
        job.setReducerClass(HourlyReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(DoubleWritable.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(job, new Path(inputPath));
        FileOutputFormat.setOutputPath(job, new Path(outputPath));

        return job.waitForCompletion(true);
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("Usage: HourlyDemandAnalysis <input_path> <output_path>");
            System.exit(1);
        }
        Configuration conf = new Configuration();
        boolean success = runJob(conf, args[0], args[1]);
        System.exit(success ? 0 : 1);
    }
}
