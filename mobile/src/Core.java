package io.github.eightist7.mallowmobile;

import java.io.*;
import java.util.*;
import java.nio.*;
import java.security.*;
import java.net.*;

final class Core {
    static final String[] names=("Drop PDF Office Notes Mail Calendar Board Convert Search Scan Print Translate "+
        "Studio Capture Play Music Photos Beat Voice Cast Games Chat Connect Verify Space Download Meet Remote Sync Browser "+
        "Code Terminal Lab DB Web Auto API XRay AI VM Shield Vault Undo Fix Backup Monitor Privacy Store Settings Rescue Explorer").split(" ");
    static final String[] categories={"Everyday","Media","Connect","Develop","System"};
    static int category(int i){return i<12?0:i<21?1:i<30?2:i<40?3:4;}
    static String hex(byte[] b) {
        StringBuilder s=new StringBuilder();
        for(byte x:b)s.append(String.format(Locale.ROOT,"%02x",x&255));
        return s.toString();
    }
    static String hash(InputStream in)throws Exception{
        MessageDigest md=MessageDigest.getInstance("SHA-256");
        byte[] buf=new byte[65536];
        for(int n;(n=in.read(buf))!=-1;)md.update(buf,0,n);
        return hex(md.digest());
    }
    static byte[] read(InputStream in,int limit)throws IOException{
        ByteArrayOutputStream out=new ByteArrayOutputStream();
        byte[] b=new byte[16384];
        for(int n;(n=in.read(b))!=-1;){
            if(out.size()+n>limit)throw new IOException("File exceeds this tool's size limit.");
            out.write(b,0,n);
        }
        return out.toByteArray();
    }
    static String https(String raw)throws Exception{
        URI uri=new URI(raw.trim());
        if(!"https".equalsIgnoreCase(uri.getScheme())||uri.getHost()==null||uri.getUserInfo()!=null||uri.getPort()>65535)
            throw new IOException("Use an HTTPS address without embedded credentials.");
        return uri.toASCIIString();
    }
    static String search(String q)throws Exception{
        q=q.trim();
        if(q.isEmpty())throw new IOException("Enter a search or website.");
        if(q.contains("://"))return https(q);
        if(q.matches("(?i)[a-z0-9.-]+\\.[a-z]{2,}(/\\S*)?"))return https("https://"+q);
        return "https://html.duckduckgo.com/html/?q="+URLEncoder.encode(q,"UTF-8");
    }
    static String inspect(byte[] b)throws IOException{
        if(b.length<32)throw new IOException("Incomplete QCOW2 header");
        ByteBuffer buf=ByteBuffer.wrap(b);
        if(buf.getInt()!=0x514649fb)throw new IOException("Not QCOW2");
        int v=buf.getInt();
        long bytes=buf.getLong(24);
        if((v!=2&&v!=3)||bytes<0)throw new IOException("Unsupported header");
        return "QCOW2 version "+v+"\nVirtual capacity "+bytes+" bytes";
    }
    static byte[] drums(String pattern,int tempo)throws Exception{
        if(!pattern.matches("[KH.]{1,64}")||tempo<40||tempo>240)throw new IOException("Use K, H and . for up to 64 steps, 40–240 BPM.");
        int rate=22050,step=rate*15/tempo,len=step*pattern.length()*2;
        ByteBuffer b=ByteBuffer.allocate(44+len).order(ByteOrder.LITTLE_ENDIAN);
        b.put("RIFF".getBytes("US-ASCII")).putInt(36+len).put("WAVEfmt ".getBytes("US-ASCII")).putInt(16)
            .putShort((short)1).putShort((short)1).putInt(rate).putInt(rate*2).putShort((short)2).putShort((short)16)
            .put("data".getBytes("US-ASCII")).putInt(len);
        for(char c:pattern.toCharArray())for(int i=0;i<step;i++){
            double t=(double)i/rate;
            b.putShort((short)(c=='.'?0:26000*Math.sin(t*(c=='K'?390:17112))*Math.exp(-t*(c=='K'?21:62))));
        }
        return b.array();
    }
    static String rank(String text,String query){
        Set<String> words=new HashSet<>(Arrays.asList(query.toLowerCase(Locale.ROOT).split("[^\\p{L}\\p{N}]+")));
        words.remove("");
        int best=0;String answer="No matching sentence.";
        for(String s:text.split("[.!?।\\n]+")){
            Set<String> unique=new HashSet<>(Arrays.asList(s.toLowerCase(Locale.ROOT).split("[^\\p{L}\\p{N}]+")));
            unique.retainAll(words);
            if(unique.size()>best){answer=s.trim();best=unique.size();}
        }
        return answer;
    }
}
