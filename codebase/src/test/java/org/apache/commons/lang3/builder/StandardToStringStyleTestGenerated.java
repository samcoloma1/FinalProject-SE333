package org.apache.commons.lang3.builder;

import org.junit.Test;

import static org.junit.Assert.assertTrue;

public class StandardToStringStyleTestGenerated {

    @Test
    public void testSimpleField() {
        StandardToStringStyle style = new StandardToStringStyle();
        String s = new ToStringBuilder(this, style).append("a", 1).toString();
        // Ensure field name and value are present
        assertTrue(s.contains("a="));
        assertTrue(s.contains("1"));
    }

    @Test
    public void testNullFieldDoesNotThrow() {
        StandardToStringStyle style = new StandardToStringStyle();
        String s = new ToStringBuilder(this, style).append("n", (Object) null).toString();
        // We assert the string contains the field name; exact null representation may vary
        assertTrue(s.contains("n="));
    }

    @Test
    public void testArrayFieldFormatting() {
        StandardToStringStyle style = new StandardToStringStyle();
        int[] arr = new int[]{1, 2, 3};
        String s = new ToStringBuilder(this, style).append("arr", arr).toString();
        // Check field name and that array elements are included
        assertTrue(s.contains("arr="));
        assertTrue(s.contains("1"));
        assertTrue(s.contains("2"));
        assertTrue(s.contains("3"));
    }
}

