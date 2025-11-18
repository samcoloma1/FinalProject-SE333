/*
 * Licensed to the Apache Software Foundation (ASF) under one or more
 * contributor license agreements.  See the NOTICE file distributed with
 * this work for additional information regarding copyright ownership.
 * The ASF licenses this file to You under the Apache License, Version 2.0
 * (the "License"); you may not use this file except in compliance with
 * the License.  You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
package org.apache.commons.lang3.builder;

import static org.junit.Assert.*;

import org.junit.Test;

/**
 * Additional unit tests for {@link StandardToStringStyle} to increase
 * coverage of setters/getters and protected helper behavior.
 */
public class StandardToStringStyleAdditionalTest {

    @Test
    public void testNullConversionsForSetters() {
        final StandardToStringStyle style = new StandardToStringStyle();

        // null strings should be converted to empty strings
        style.setArrayStart(null);
        style.setArrayEnd(null);
        style.setArraySeparator(null);
        style.setContentStart(null);
        style.setContentEnd(null);
        style.setFieldNameValueSeparator(null);
        style.setFieldSeparator(null);
        style.setNullText(null);
        style.setSizeStartText(null);
        style.setSizeEndText(null);
        style.setSummaryObjectStartText(null);
        style.setSummaryObjectEndText(null);

        assertEquals("", style.getArrayStart());
        assertEquals("", style.getArrayEnd());
        assertEquals("", style.getArraySeparator());
        assertEquals("", style.getContentStart());
        assertEquals("", style.getContentEnd());
        assertEquals("", style.getFieldNameValueSeparator());
        assertEquals("", style.getFieldSeparator());
        assertEquals("", style.getNullText());
        assertEquals("", style.getSizeStartText());
        assertEquals("", style.getSizeEndText());
        assertEquals("", style.getSummaryObjectStartText());
        assertEquals("", style.getSummaryObjectEndText());
    }

    @Test
    public void testFieldSeparatorAtStartAndEndBehavior() {
        final StandardToStringStyle style = new StandardToStringStyle();
        style.setUseShortClassName(true);
        style.setUseIdentityHashCode(false);
        style.setFieldSeparator("|");

        // When fieldSeparatorAtStart is true, appendStart should add separator after contentStart
        style.setFieldSeparatorAtStart(true);
        final StringBuffer buf1 = new StringBuffer();
        style.appendStart(buf1, "abc"); // object is non-null
        assertEquals("String[|", buf1.toString());

        // When fieldSeparatorAtEnd is false, appendEnd should remove a trailing separator
        final StringBuffer buf2 = new StringBuffer();
        buf2.append("String[foo|");
        style.setFieldSeparatorAtEnd(false);
        style.appendEnd(buf2, "abc");
        assertEquals("String[foo]", buf2.toString());
    }

    @Test
    public void testAppendSummarySizeProducesExpectedFormat() {
        final StandardToStringStyle style = new StandardToStringStyle();
        final StringBuffer buf = new StringBuffer();
        // default size start/end are '<size=' and '>'
        style.appendSummarySize(buf, null, 7);
        assertEquals("<size=7>", buf.toString());
    }

    @Test
    public void testDefaultFullDetailLogic() {
        final StandardToStringStyle style = new StandardToStringStyle();
        // default is true
        assertTrue(style.isDefaultFullDetail());
        // protected isFullDetail handles null -> defaultFullDetail
        style.setDefaultFullDetail(false);
        assertFalse(style.isDefaultFullDetail());
        // call protected method via same-package access
        assertFalse(style.isFullDetail(null));
        assertTrue(style.isFullDetail(Boolean.TRUE));
        assertFalse(style.isFullDetail(Boolean.FALSE));
    }

}
