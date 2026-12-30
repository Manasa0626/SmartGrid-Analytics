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
 * Job 3: Renewable Generation Analysis (Solar and Wind).
 * Computes solar, wind, and combined renewable production alongside renewable penetration percentage.
 */
public class RenewableGenerationAnalysis {

    public static class RenewableMapper extends Mapper<LongWritable, Text, Text, Text> {
        private final Text outKey = new Text();
        private final Text outVal = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
            RecordParser parser = new RecordParser(value.toString());
            if (parser.isValid) {
                // Key: YYYY-MM
                String monthKey = String.format("%04d-%02d", parser.year, parser.month);
                outKey.set(monthKey);
                // Value: solarMw \t windMw \t totalGenMw
                outVal.set(parser.solarMw + "\t" + parser.windMw + "\t" + parser.totalGenMw);
                context.write(outKey, outVal);
            }
        }
    }

    public static class RenewableReducer extends Reducer<Text, Text, Text, Text> {
        private final Text resultVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context) throws IOException, InterruptedException {
            long count = 0;
            double sumSolar = 0.0;
            double sumWind = 0.0;
            double sumTotalGen = 0.0;

            for (Text val : values) {
                String[] parts = val.toString().split("\t");
                if (parts.length >= 3) {
                    try {
                        double solar = Double.parseDouble(parts[0]);
                        double wind = Double.parseDouble(parts[1]);
                        double tot = Double.parseDouble(parts[2]);

                        sumSolar += solar;
                        sumWind += wind;
                        sumTotalGen += tot;
                        count++;
                    } catch (NumberFormatException ignored) {
                    }
                }
            }

            if (count > 0) {
                double avgSolar = sumSolar / count;
                double avgWind = sumWind / count;
                double totalRenewable = sumSolar + sumWind;
                double avgRenewable = totalRenewable / count;
                double rePenetrationPct = (sumTotalGen > 0.0) ? (totalRenewable / sumTotalGen) * 100.0 : 0.0;

                // Output: count \t avg_solar \t avg_wind \t avg_re \t sum_solar \t sum_wind \t re_share_pct
                String out = String.format("%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f%%",
                        count, avgSolar, avgWind, avgRenewable, sumSolar, sumWind, rePenetrationPct);
                resultVal.set(out);
                context.write(key, resultVal);
            }
        }
    }

    public static boolean runJob(Configuration conf, String inputPath, String outputPath) throws Exception {
        Job job = Job.getInstance(conf, "SmartGrid - Job 3: Renewable Generation Analysis");
        job.setJarByClass(RenewableGenerationAnalysis.class);

        job.setMapperClass(RenewableMapper.class);
        job.setReducerClass(RenewableReducer.class);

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
            System.err.println("Usage: RenewableGenerationAnalysis <input_path> <output_path>");
            System.exit(1);
        }
        Configuration conf = new Configuration();
        boolean success = runJob(conf, args[0], args[1]);
        System.exit(success ? 0 : 1);
    }
}
