package io.github.eightist7.mallowmobile;

import android.widget.*;
import android.view.*;
import android.content.*;
import org.junit.*;
import org.junit.runner.RunWith;
import org.robolectric.*;
import org.robolectric.annotation.*;
import static org.junit.Assert.*;
import java.util.*;
import java.io.*;
import java.nio.*;

@RunWith(RobolectricTestRunner.class)
@Config(manifest=Config.NONE,sdk={26,34,35})
@GraphicsMode(GraphicsMode.Mode.LEGACY)
@SQLiteMode(SQLiteMode.Mode.LEGACY)
public class MobileTest {
    Main app;
    org.robolectric.android.controller.ActivityController<Main> lifecycle;
    @Before public void start(){lifecycle=Robolectric.buildActivity(Main.class).setup();app=lifecycle.get();}
    @After public void finish(){lifecycle.pause().stop().destroy();}
    void open(String name){app.open(Arrays.asList(Core.names).indexOf(name));}
    EditText input(int index){
        for(int i=0;i<app.page.getChildCount();i++){
            View v=app.page.getChildAt(i);
            if(v instanceof EditText&&index--==0)return (EditText)v;
        }
        throw new AssertionError("Missing input");
    }
    void tap(String prefix){
        for(int i=0;i<app.page.getChildCount();i++){
            View v=app.page.getChildAt(i);
            if(v instanceof Button&&((Button)v).getText().toString().startsWith(prefix)){v.performClick();return;}
        }
        throw new AssertionError("Missing button "+prefix);
    }
    @Test public void allScreens(){
        assertEquals(51,new HashSet<>(Arrays.asList(Core.names)).size());
        for(int i=0;i<Core.names.length;i++){
            app.open(i);assertEquals(i,app.current);
            assertEquals(Core.names[i],((TextView)app.page.getChildAt(1)).getText().toString());
            int n=0;
            for(int j=0;j<app.page.getChildCount();j++)if(app.page.getChildAt(j) instanceof Button)n++;
            assertTrue(Core.names[i],n>=2);
        }
        tap("‹");assertEquals(-1,app.current);
    }
    @Test public void noteUndoSearch(){
        open("Notes");input(0).setText("नमस्ते");tap("Save");input(0).setText("next");tap("Save");
        open("Undo");tap("Restore");open("Notes");assertEquals("नमस्ते",input(0).getText().toString());
        open("Search");input(0).setText("नम");tap("Search");assertTrue(app.output.getText().toString().contains("नमस्ते"));
    }
    @Test public void sharePicker(){
        open("Drop");tap("Choose");
        Intent i=Shadows.shadowOf(app).getNextStartedActivity();
        assertEquals(Intent.ACTION_OPEN_DOCUMENT,i.getAction());
        assertTrue(i.hasCategory(Intent.CATEGORY_OPENABLE));
    }
    @Test public void guardrails(){
        open("Terminal");input(0).setText("ls;echo hi");tap("Run");assertTrue(app.output.getText().toString().contains("allowed"));
        open("API");input(0).setText("file:///data");tap("Send GET");assertTrue(app.output.getText().toString().contains("HTTPS"));
        open("Beat");input(1).setText("0");tap("Render");assertTrue(app.output.getText().toString().contains("BPM"));
    }

    @Test public void openAcrossLauncher(){
        android.widget.LinearLayout grid=(android.widget.LinearLayout)app.page.getChildAt(4);
        for(int i=0;i<51;i++){
            input(0).setText(Core.names[i]);
            boolean found=false;
            for(int j=0;j<grid.getChildCount();j++)if(grid.getChildAt(j) instanceof LinearLayout){
                LinearLayout row=(LinearLayout)grid.getChildAt(j);
                for(int k=0;k<row.getChildCount();k++){
                    if(Core.names[i].contentEquals(row.getChildAt(k).getContentDescription())){
                        row.getChildAt(k).performClick();found=true;break;
                    }
                }
                if(found)break;
            }
            assertTrue(Core.names[i],found);assertEquals(i,app.current);
            app.onBackPressed();assertEquals(-1,app.current);
            grid=(LinearLayout)app.page.getChildAt(4);
        }
    }
    @Test public void db(){
        open("DB");input(0).setText("x'); DROP TABLE snippets; --");tap("Insert");tap("Read");
        assertTrue(app.output.getText().toString().contains("DROP TABLE"));
    }
    @Test public void fileActions(){
        for(String[] v:new String[][]{{"PDF","Choose PDF"},{"Convert","Choose image"},{"Scan","Choose image"},
            {"Studio","Choose image"},{"Photos","Choose image"},{"Play","Play audio"},{"Music","Read track"},
            {"Verify","Hash"},{"Shield","Hash"},{"Space","Import"},{"Sync","Choose two"},{"Auto","Preview copy"},
            {"Explorer","Browse"},{"Rescue","Copy selected"},{"Backup","Import"},{"VM","Inspect disk"}}){
            open(v[0]);tap(v[1]);assertEquals(v[0],Intent.ACTION_OPEN_DOCUMENT,Shadows.shadowOf(app).getNextStartedActivity().getAction());
        }
    }
    @Test public void exports(){
        for(String[] pair:new String[][]{{"Beat","Render"},{"Notes","Export"},{"Code","Export"},{"Board","Export"},{"Web","Export"}}){
            open(pair[0]);tap(pair[1]);assertEquals(pair[0],Intent.ACTION_CREATE_DOCUMENT,Shadows.shadowOf(app).getNextStartedActivity().getAction());
        }
    }
    @Test public void externalActions(){
        for(String[] pair:new String[][]{{"Calendar","Set date"},{"Mail","Review"},{"Capture","Open photo"},{"Voice","Record"},{"Cast","Choose a display"},{"Connect","Pair"},{"Chat","Send"},{"Translate","Choose a text"},{"Settings","Display"},{"Privacy","Review"}}){
            open(pair[0]);tap(pair[1]);assertNotNull(pair[0],Shadows.shadowOf(app).getNextStartedActivity());
        }
    }
    @Test public void localTools(){
        open("AI");input(0).setText("Apples grow. Trees bloom.");input(1).setText("trees");tap("Find");
        assertEquals("Trees bloom",app.output.getText().toString());
        open("Code");input(0).setText("{\"a\":1}");tap("Format");assertTrue(input(0).getText().toString().contains("\n"));
        open("XRay");tap("Inspect");assertTrue(app.output.getText().toString().contains("PID"));
        open("Vault");tap("Decrypt");assertTrue(app.output.getText().toString().contains("No encrypted"));
        app.onBackPressed();
    }

    @Test public void diagnostics(){
        for(String tool:new String[]{"Monitor","Fix"}){
            open(tool);tap("Check memory");
            assertTrue(app.output.getText().toString().contains("storage"));
        }
        open("Games");tap("Find");assertEquals(-2,app.current);
        open("Terminal");input(0).setText("not-allowed");tap("Run");
        assertTrue(app.output.getText().toString().contains("allowed"));
        open("Lab");input(0).setText("999");tap("Test");
        assertTrue(app.output.getText().toString().contains("digits"));
    }
    @Test public void links(){
        open("Browser");input(0).setText("tea & coffee");tap("Bookmark address");assertTrue(app.prefs.contains("links"));
        open("Privacy");tap("Clear browser");assertFalse(app.prefs.contains("links"));
        open("Remote");input(0).setText("bad host");tap("Open in an");assertTrue(app.output.getText().toString().contains("Invalid"));
        open("Meet");tap("Create");assertTrue(input(0).getText().toString().startsWith("https://meet.jit.si/"));
        open("Store");input(0).setText("file manager");tap("Search F-Droid");
        assertTrue(Shadows.shadowOf(app).getNextStartedActivity().getDataString().contains("file%20manager"));
        open("Download");input(0).setText("http://example.net");tap("Queue");assertTrue(app.output.getText().toString().contains("HTTPS"));
    }
    @Test public void localSpaceAndOffice(){
        open("Space");tap("Import");assertEquals(Intent.ACTION_OPEN_DOCUMENT,Shadows.shadowOf(app).getNextStartedActivity().getAction());
        open("Office");input(0).setText("Title");tap("Export a copy");assertEquals(Intent.ACTION_CREATE_DOCUMENT,Shadows.shadowOf(app).getNextStartedActivity().getAction());
        open("Print");assertEquals("Text to print or save as PDF",input(0).getHint().toString());
    }
}
