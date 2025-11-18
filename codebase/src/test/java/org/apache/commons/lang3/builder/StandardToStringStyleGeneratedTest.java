package org.apache.commons.lang3.builder;

import org.junit.Test;

import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertEquals;

public class StandardToStringStyleGeneratedTest {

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

    // Helper to create the same StandardToStringStyle setup used elsewhere in tests
    private StandardToStringStyle createStandardStyle() {
        final StandardToStringStyle s = new StandardToStringStyle();
        s.setUseShortClassName(true);
        s.setUseIdentityHashCode(false);
        s.setArrayStart("[");
        s.setArraySeparator(", ");
        s.setArrayEnd("]");
        s.setNullText("%NULL%");
        s.setSizeStartText("%SIZE=");
        s.setSizeEndText("%");
        s.setSummaryObjectStartText("%");
        s.setSummaryObjectEndText("%");
        return s;
    }

    @Test
    public void testNullFieldValues_strict() {
        final StandardToStringStyle s = createStandardStyle();
        final Object base = new Object();
        final String out = new ToStringBuilder(base, s)
                .append("a", (Object) null)
                .append("b", 5)
                .toString();

        // Must use the configured null text and include the numeric value
        assertTrue("expected null placeholder for 'a'", out.contains("a=%NULL%"));
        assertTrue("expected 'b=5' present", out.contains("b=5"));

        // Ensure ordering: the 'a' field should appear before 'b'
        assertTrue("expected 'a' before 'b'", out.indexOf("a=%NULL%") < out.indexOf("b=5"));
    }

    @Test
    public void testEmptyArrayAndArrayWithNullElements() {
        final StandardToStringStyle s = createStandardStyle();
        final Object base = new Object();

        // Empty array -> explicit empty brackets
        final String outEmpty = new ToStringBuilder(base, s)
                .append("arr", (Object) new String[0], true)
                .toString();
        assertTrue("empty array should render as []", outEmpty.contains("arr=[]"));

        // Array containing a null element should show the null placeholder in-position
        final String[] withNull = new String[] { null, "x" };
        final String outWithNull = new ToStringBuilder(base, s)
                .append("arr", (Object) withNull, true)
                .toString();
        assertTrue("array with null should contain %NULL% at element 0",
                outWithNull.contains("arr=[%NULL%, x]"));
    }

    @Test
    public void testArrayAppendVariants_objectVsTypedArray() {
        final StandardToStringStyle s = createStandardStyle();
        final Object base = new Object();
        final String[] arr = new String[] { "a", "b" };

        // append(array) vs append((Object) array) should produce the same textual representation
        final String typed = new ToStringBuilder(base, s).append("arr", arr, true).toString();
        final String objectWrapped = new ToStringBuilder(base, s).append("arr", (Object) arr, true).toString();
        assertEquals("array append variants must match", typed, objectWrapped);
    }

    @Test
    public void testMultiLineStyle_includesLineBreaks_and_preservesFieldOrder() {
        // Use the provided MULTI_LINE_STYLE constant
        final ToStringStyle multi = ToStringStyle.MULTI_LINE_STYLE;
        final Object base = new Object();

        final String out = new ToStringBuilder(base, multi)
                .append("first", 1)
                .append("second", 2)
                .toString();

        // Multi-line output MUST include at least one line break
        assertTrue("multi-line style must contain line breaks", out.contains(System.lineSeparator()));

        // Field values must be present and in the same order appended
        assertTrue("must contain first field", out.contains("first=1"));
        assertTrue("must contain second field", out.contains("second=2"));
        assertTrue("first should precede second", out.indexOf("first=1") < out.indexOf("second=2"));
    }

    @Test
    public void testShortPrefixStyle_and_appendSuper_behaviour() {
        final ToStringStyle shortPref = ToStringStyle.SHORT_PREFIX_STYLE;

        final Object base = new Object();

        // When using the short-prefix style we expect the output to start with the simple class name
        final String out = new ToStringBuilder(base, shortPref)
                .append("a", "x")
                .toString();
        final String expectedPrefix = base.getClass().getSimpleName() + "[";
        assertTrue("short prefix style should use simple class name", out.startsWith(expectedPrefix));
        assertTrue("should include appended field", out.contains("a=x"));

        // appendSuper with a null super string should behave like not-appending a super
        final String outSuperNull = new ToStringBuilder(base, shortPref)
                .appendSuper(null)
                .append("a", "x")
                .toString();
        assertTrue("appendSuper(null) should not break output", outSuperNull.contains("a=x"));

        // appendSuper with an existing empty-super (brackets) plus an appended field should merge correctly
        final String outSuper = new ToStringBuilder(base, shortPref)
                .appendSuper(base.getClass().getSimpleName() + "[]")
                .append("a", "x")
                .toString();
        assertTrue("appendSuper(empty) should still include appended field", outSuper.contains("a=x"));
    }

    @Test
    public void testDefaultStyleInteraction_changesGlobalDefault_and_restores() {
        // Save and restore global default style; exercise using ToStringBuilder() (no explicit style)
        final ToStringStyle prev = ToStringBuilder.getDefaultStyle();
        try {
            ToStringBuilder.setDefaultStyle(ToStringStyle.SHORT_PREFIX_STYLE);
            final Object base = new Object();
            final String out = new ToStringBuilder(base).append("a", "x").toString();
            assertTrue("global default change should take effect", out.startsWith(base.getClass().getSimpleName() + "["));
            assertTrue("global default output must contain appended field", out.contains("a=x"));
        } finally {
            ToStringBuilder.setDefaultStyle(prev);
        }
    }
}
