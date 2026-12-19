package io.github.eightist7.mallowmobile;
import java.io.*;
import java.nio.*;
import java.util.*;
import static org.junit.Assert.*;
import org.junit.Test;

public class CoreTest {
    @Test public void addressBar()throws Exception{
        assertEquals("https://debian.org",Core.search("debian.org"));
        assertTrue(Core.search("C++ भारत").contains("C%2B%2B+%"));
        for(String s:new String[]{"file:///x","https://a@example.com","http://example.com","https://example.com:99999"})
            assertThrows(Exception.class,()->Core.https(s));
    }
    @Test public void verify()throws Exception{
        assertEquals("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",Core.hash(new ByteArrayInputStream("abc".getBytes())));
        assertThrows(IOException.class,()->Core.read(new ByteArrayInputStream(new byte[42]),41));
        assertEquals(0,Core.read(new ByteArrayInputStream(new byte[0]),0).length);
    }
    @Test public void wave()throws Exception{
        byte[] wav=Core.drums("KH..",120);
        assertEquals("RIFF",new String(wav,0,4,"US-ASCII"));
        assertEquals(wav.length-44,ByteBuffer.wrap(wav).order(ByteOrder.LITTLE_ENDIAN).getInt(40));
        assertThrows(Exception.class,()->Core.drums("!",120));
    }
    @Test public void disk()throws Exception{
        byte[] b=ByteBuffer.allocate(32).putInt(0x514649fb).putInt(3).putLong(24,1024L).array();
        assertTrue(Core.inspect(b).contains("1024 bytes"));
        assertThrows(IOException.class,()->Core.inspect(new byte[31]));
    }
    @Test public void retrieval(){
        assertEquals("Roses are red",Core.rank("Sky is blue. Roses are red.","red roses"));
        assertEquals("No matching sentence.",Core.rank("one","two"));
    }
}
