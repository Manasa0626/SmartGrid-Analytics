package com.smartgrid;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Unit and verification tests for RecordParser and data transformation logic.
 */
public class SmartGridTest {

    @Test
    public void testValidRecordParsing() {
        String line = "2022-04-01 14:00:00,2022,4,1,14,0,National_NLDC,185200.50,15400.20,8200.10,22000.00,135000.00,4600.00,185200.30";
        RecordParser parser = new RecordParser(line);

        assertTrue(parser.isValid, "Valid line should be marked as valid");
        assertEquals("2022-04-01 14:00:00", parser.timestamp);
        assertEquals(2022, parser.year);
        assertEquals(4, parser.month);
        assertEquals(1, parser.day);
        assertEquals(14, parser.hour);
        assertEquals(0, parser.minute);
        assertEquals("National_NLDC", parser.region);
        assertEquals(185200.50, parser.demandMw, 0.01);
        assertEquals(15400.20, parser.solarMw, 0.01);
        assertEquals(8200.10, parser.windMw, 0.01);
        assertEquals(22000.00, parser.hydroMw, 0.01);
        assertEquals(135000.00, parser.thermalMw, 0.01);
        assertEquals(4600.00, parser.nuclearMw, 0.01);
    }

    @Test
    public void testHeaderIgnored() {
        String header = "timestamp,year,month,day,hour,minute,region,demand_mw,solar_mw,wind_mw,hydro_mw,thermal_mw,nuclear_mw,total_gen_mw";
        RecordParser parser = new RecordParser(header);
        assertFalse(parser.isValid, "Header line must be ignored");
    }

    @Test
    public void testNegativeNoiseClamped() {
        String noisy = "2022-08-01 00:00:00,2022,8,1,0,0,National_NLDC,120000.00,-38.75,5000.00,20000.00,90000.00,4000.00,119000.00";
        RecordParser parser = new RecordParser(noisy);

        assertTrue(parser.isValid);
        assertEquals(0.0, parser.solarMw, 0.0001, "Negative solar noise must be clamped to 0.0");
    }

    @Test
    public void testMalformedRowHandledGracefully() {
        String bad1 = "corrupted line without commas";
        RecordParser parser1 = new RecordParser(bad1);
        assertFalse(parser1.isValid, "Corrupted line must be marked invalid without throwing exception");

        String bad2 = "2022-04-01,bad_year,bad_month,1,14,0,Region,not_a_number,0,0,0,0,0,0";
        RecordParser parser2 = new RecordParser(bad2);
        assertFalse(parser2.isValid, "Non-numeric values in year/demand must be handled safely");
    }

    @Test
    public void testNullOrEmptyLine() {
        RecordParser parserNull = new RecordParser(null);
        assertFalse(parserNull.isValid);

        RecordParser parserEmpty = new RecordParser("   ");
        assertFalse(parserEmpty.isValid);
    }
}
