package io.github.eightist7.mallowmobile;

import android.app.*;
import android.content.*;
import android.content.pm.*;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.graphics.pdf.*;
import android.media.*;
import android.net.Uri;
import android.os.*;
import android.provider.*;
import android.text.*;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import android.database.sqlite.SQLiteDatabase;
import android.database.Cursor;
import android.security.keystore.*;
import java.io.*;
import java.net.*;
import java.util.*;
import java.util.concurrent.*;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import javax.crypto.*;
import javax.crypto.spec.GCMParameterSpec;
import org.json.JSONObject;

public class Main extends Activity {
    static final int ink=0xff302141,purple=0xff583586,muted=0xff695d76,cream=0xfffaf7fc;
    static final int[] colors={0xff63429c,0xffb34759,0xff146f72,0xff325ba7,0xff895020};
    LinearLayout page;
    ScrollView scroll;
    SharedPreferences prefs;
    TextView output;
    WebView browser;
    int current=-1, generation=0;
    final ExecutorService jobs=Executors.newSingleThreadExecutor();
    interface Action {void go()throws Exception;}
    interface Pick {void accept(Uri u)throws Exception;}
    Pick pending;
    int pendingScreen;
    interface Work {String run()throws Exception;}
    int dp(int i){return Math.round(i*getResources().getDisplayMetrics().density);}
    GradientDrawable shape(int color,int corner){
        GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(corner));return d;
    }
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        prefs=getSharedPreferences("local",MODE_PRIVATE);
        getWindow().setStatusBarColor(cream);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
        scroll=new ScrollView(this);
        scroll.setBackgroundColor(cream);
        scroll.setFillViewport(true);
        if(Build.VERSION.SDK_INT>=35)scroll.setOnApplyWindowInsetsListener((v,i)->{
            Insets s=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
            v.setPadding(s.left,s.top,s.right,s.bottom);return i;
        });
        page=new LinearLayout(this);page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(18),dp(14),dp(18),dp(36));scroll.addView(page);
        setContentView(scroll);
        home();
        int target=getIntent().getIntExtra("tool",-1);
        if(target>=0&&target<Core.names.length)safe(()->open(target));
    }
    @Override public void onBackPressed(){
        if(browser!=null&&browser.canGoBack())browser.goBack();
        else if(current!=-1)home();
        else if(!Intent.ACTION_MAIN.equals(getIntent().getAction())||!getIntent().hasCategory(Intent.CATEGORY_HOME))super.onBackPressed();
    }
    @Override protected void onDestroy(){generation++;releaseBrowser();jobs.shutdownNow();super.onDestroy();}
    void releaseBrowser(){
        if(browser!=null){page.removeView(browser);browser.destroy();browser=null;}
    }
    void reset(int id){
        if(id>=0&&Core.names[id].equals("Vault"))getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_SECURE);
        generation++;current=id;releaseBrowser();page.removeAllViews();output=null;
        scroll.scrollTo(0,0);
    }
    TextView label(String text,int size,int color){
        TextView v=new TextView(this);v.setText(text);v.setTextSize(size);v.setTextColor(color);
        v.setPadding(0,dp(6),0,dp(6));if(size>=20)v.setTypeface(Typeface.DEFAULT_BOLD);
        return v;
    }
    TextView text(String s){TextView t=label(s,15,muted);page.addView(t);return t;}
    void title(String s){page.addView(label(s,28,ink));}
    void error(Exception e){String detail=e.getMessage();show(detail==null?e.getClass().getSimpleName():detail);}
    void safe(Action op){try{op.go();}catch(ActivityNotFoundException e){show("No compatible app was found on this phone.");}catch(Exception e){error(e);}}
    Button button(String s,Action op){
        Button b=new Button(this);b.setText(s);b.setAllCaps(false);b.setTextSize(15);b.setTextColor(Color.WHITE);
        b.setMinHeight(dp(50));b.setPadding(dp(12),dp(9),dp(12),dp(9));b.setBackground(shape(purple,16));
        b.setOnClickListener(v->safe(op));return b;
    }
    void add(View v,int h){LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,h);p.topMargin=dp(9);page.addView(v,p);}
    Button action(String s,Action op){Button b=button(s,op);add(b,-2);return b;}
    EditText field(String hint,boolean multi){
        EditText e=new EditText(this);e.setHint(hint);e.setTextSize(16);e.setTextColor(ink);e.setHintTextColor(muted);
        e.setBackground(shape(0xffeee8f5,16));e.setPadding(dp(14),dp(14),dp(14),dp(14));
        e.setSingleLine(!multi);e.setMinLines(multi?5:1);e.setGravity(Gravity.TOP);add(e,-2);return e;
    }
    EditText field(String s){return field(s,false);}
    String val(EditText e){return e.getText().toString();}
    void show(String s){
        if(output==null){output=text("");output.setTextIsSelectable(true);output.setTextColor(ink);}
        output.setText(s);output.announceForAccessibility(s.length()<100?s:"Result ready");
    }
    void work(Work task){
        int screen=generation;show("Working…");
        jobs.execute(()->{try{String r=task.run();runOnUiThread(()->{if(screen==generation)show(r);});}
            catch(Exception e){runOnUiThread(()->{if(screen==generation)error(e);});}});
    }
    void home(){
        reset(-1);
        TextView badge=label("  M   /   MOBILE     •     ALPHA 1",12,purple);
        badge.setTypeface(Typeface.DEFAULT_BOLD);page.addView(badge);title("MallowOS");
        EditText filter=field("Search 51 tools");
        action("Installed apps  ↗",()->drawer(false));
        LinearLayout cards=new LinearLayout(this);cards.setOrientation(LinearLayout.VERTICAL);add(cards,-2);
        draw(cards,"");
        text("Hold any tool to pin it to a compatible Android home screen.");
        filter.addTextChangedListener(new TextWatcher(){
            public void beforeTextChanged(CharSequence s,int start,int count,int after){}
            public void onTextChanged(CharSequence s,int start,int before,int count){draw(cards,s.toString().trim().toLowerCase(Locale.ROOT));}
            public void afterTextChanged(Editable e){}
        });
    }
    void draw(LinearLayout cards,String q){
        cards.removeAllViews();int last=-1,count=0;LinearLayout row=null;
        for(int i=0;i<Core.names.length;i++){
            String name=Core.names[i];int cat=Core.category(i);int id=i;
            if(!name.toLowerCase(Locale.ROOT).contains(q))continue;
            if(last!=cat){last=cat;count=0;TextView h=label(Core.categories[cat],20,ink);h.setPadding(dp(4),dp(22),0,dp(8));cards.addView(h);}
            if(count++%3==0){
                row=new LinearLayout(this);row.setWeightSum(3);cards.addView(row);
            }
            LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);tile.setGravity(Gravity.CENTER);
            tile.setPadding(0,dp(12),0,dp(4));tile.setBackground(shape(Color.WHITE,18));
            TextView mark=label(name.substring(0,Math.min(2,name.length())),17,Color.WHITE);
            mark.setTypeface(Typeface.DEFAULT_BOLD);mark.setGravity(Gravity.CENTER);mark.setBackground(shape(colors[cat],15));
            tile.addView(mark,dp(46),dp(46));tile.addView(label(name,14,ink));tile.setContentDescription(name);
            tile.setOnLongClickListener(v->{safe(()->pin(id));return true;});
            tile.setOnClickListener(v->safe(()->open(id)));tile.setFocusable(true);
            LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-2,1);p.setMargins(dp(4),dp(4),dp(4),dp(4));row.addView(tile,p);
        }
        if(last<0)cards.addView(label("No matches",16,muted));
    }
    void pin(int id){
        ShortcutManager sm=getSystemService(ShortcutManager.class);
        if(sm==null||!sm.isRequestPinShortcutSupported()){
            Toast.makeText(this,"This launcher does not support pinning.",Toast.LENGTH_SHORT).show();return;
        }
        Intent intent=new Intent(this,Main.class).setAction(Intent.ACTION_VIEW).putExtra("tool",id);
        ShortcutInfo shortcut=new ShortcutInfo.Builder(this,"mallow-"+Core.names[id])
            .setShortLabel(Core.names[id])
            .setIcon(android.graphics.drawable.Icon.createWithResource(this,getApplicationInfo().icon))
            .setIntent(intent).build();
        sm.requestPinShortcut(shortcut,null);
    }
    void header(int id,String name){
        reset(id);Button back=action("‹   All tools",this::home);
        back.setBackground(shape(0xffede5f7,14));back.setTextColor(purple);
        title(name);
    }
    void drawer(boolean games){
        header(-2,games?"Games":"Installed apps");
        Intent query=new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        PackageManager pm=getPackageManager();List<ResolveInfo> all=new ArrayList<>(pm.queryIntentActivities(query,0));
        all.sort(new ResolveInfo.DisplayNameComparator(pm));
        int n=0;
        for(ResolveInfo r:all){
            ApplicationInfo info=r.activityInfo.applicationInfo;
            if(getPackageName().equals(info.packageName)||games&&info.category!=ApplicationInfo.CATEGORY_GAME)continue;
            n++;
            action(r.loadLabel(pm).toString(),()->startActivity(Intent.makeMainActivity(new ComponentName(info.packageName,r.activityInfo.name))));
        }
        if(n==0)text("No matching launcher entries found.");
    }
    void external(String label,String setting){action(label,()->startActivity(new Intent(setting)));}
    void pick(String type,Pick job){
        request(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(type),job);
    }
    void request(Intent i,Pick job){
        pending=job;pendingScreen=generation;
        startActivityForResult(i,18);
    }
    @Override protected void onActivityResult(int code,int result,Intent data){
        super.onActivityResult(code,result,data);
        if(code!=18)return;
        Pick p=pending;pending=null;
        if(result==RESULT_OK&&data!=null&&data.getData()!=null&&p!=null&&pendingScreen==generation){
            Uri uri=data.getData();
            if(ContentResolver.SCHEME_CONTENT.equals(uri.getScheme()))safe(()->p.accept(uri));
            else show("Select a file through Android's document picker.");
        }
    }
    InputStream stream(Uri u)throws Exception{
        InputStream in=getContentResolver().openInputStream(u);
        if(in==null)throw new IOException("Cannot open file");return in;
    }
    byte[] read(Uri u,int size)throws Exception{try(InputStream in=stream(u)){return Core.read(in,size);}}
    String digest(Uri u)throws Exception{try(InputStream in=stream(u)){return Core.hash(in);}}
    void export(String name,String type,byte[] bytes){
        request(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(type).putExtra(Intent.EXTRA_TITLE,name),u->work(()->{
            try(OutputStream out=getContentResolver().openOutputStream(u,"wt")){
                if(out==null)throw new IOException("Could not save");out.write(bytes);
            }return "Saved "+bytes.length+" bytes.";
        }));
    }
    void saveText(String name,String content){export(name,"text/plain",content.getBytes(StandardCharsets.UTF_8));}
    void view(Uri u,String type){startActivity(new Intent(Intent.ACTION_VIEW).setDataAndType(u,type).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION));}
    void share(Uri u){
        String mime=getContentResolver().getType(u);
        Intent i=new Intent(Intent.ACTION_SEND).setType(mime==null?"application/octet-stream":mime).putExtra(Intent.EXTRA_STREAM,u);
        i.setClipData(ClipData.newRawUri("File",u));i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        startActivity(Intent.createChooser(i,"Share using"));
    }
    void saveNote(String s){
        prefs.edit().putString("before",prefs.getString("note","")).putString("note",s).apply();
        show("Saved on this device.");
    }
    void open(int id){
        String name=Core.names[id];header(id,name);
        switch(name){
        case "Drop":
            text("Select one file, then choose Quick Share, Bluetooth or another Android sharing service.");
            action("Choose file to share",()->pick("*/*",this::share));break;
        case "PDF": pdfView();break;
        case "Office":case "Code":case "Notes":{
            boolean notes=name.equals("Notes");
            EditText e=field(notes?"Write your note":"Edit plain text or Markdown",true);
            if(notes){e.setText(prefs.getString("note",""));action("Save note",()->saveNote(val(e)));}
            if(name.equals("Code")){e.setTypeface(Typeface.MONOSPACE);action("Format JSON object",()->e.setText(new JSONObject(val(e)).toString(2)));}
            action("Open text up to 1 MiB",()->pick("*/*",u->e.setText(new String(read(u,1048576),StandardCharsets.UTF_8))));
            action("Export a copy",()->saveText(name+".txt",val(e)));
            if(name.equals("Office"))action("Export a text document as PDF",()->document(val(e)));
            if(name.equals("Office"))action("Open office file in another app",()->pick("*/*",u->view(u,getContentResolver().getType(u))));
            break;}
        case "Mail":{
            EditText to=field("Recipient"),sub=field("Subject"),body=field("Email",true);
            action("Review in mail app",()->startActivity(new Intent(Intent.ACTION_SENDTO,Uri.parse("mailto:"+Uri.encode(val(to),"@"))).putExtra(Intent.EXTRA_SUBJECT,val(sub)).putExtra(Intent.EXTRA_TEXT,val(body))));break;}
        case "Calendar":{
            EditText event=field("Event title"),place=field("Location");
            action("Set date in calendar",()->startActivity(new Intent(Intent.ACTION_INSERT,CalendarContract.Events.CONTENT_URI).putExtra(CalendarContract.Events.TITLE,val(event)).putExtra(CalendarContract.Events.EVENT_LOCATION,val(place))));break;}
        case "Board":board();break;
        case "Convert":case "Studio":case "Scan":case "Photos":imageTool(name);break;
        case "Search":{
            EditText query=field("Search saved note and local snippets");
            action("Search",()->{
                StringBuilder hits=new StringBuilder();
                String q=val(query).toLowerCase(Locale.ROOT);
                for(String line:prefs.getString("note","").split("\n"))if(line.toLowerCase(Locale.ROOT).contains(q))hits.append(line).append('\n');
                try(Cursor c=database().rawQuery("SELECT body FROM snippets",null)){
                    while(c.moveToNext())if(c.getString(0).toLowerCase(Locale.ROOT).contains(q))hits.append(c.getString(0)).append('\n');
                }show(hits.length()>0?hits.toString():"No matches.");
            });break;}
        case "Print":{
            EditText e=field("Text to print or save as PDF",true);
            action("Print preview",()->{
                releaseBrowser();browser=new WebView(this);add(browser,dp(260));
                browser.setWebViewClient(new WebViewClient(){
                    public void onPageFinished(WebView v,String url){
                        if(v==browser)((android.print.PrintManager)getSystemService(PRINT_SERVICE)).print("Mallow",v.createPrintDocumentAdapter("Mallow"),null);
                    }});
                browser.loadDataWithBaseURL(null,"<meta charset=utf-8><pre style='white-space:pre-wrap'>"+TextUtils.htmlEncode(val(e))+"</pre>","text/html","UTF-8",null);
            });break;}
        case "Translate":{
            EditText e=field("Text to send to a translation app",true);
            action("Choose a text processor",()->startActivity(Intent.createChooser(new Intent(Intent.ACTION_PROCESS_TEXT).setType("text/plain").putExtra(Intent.EXTRA_PROCESS_TEXT,val(e)).putExtra(Intent.EXTRA_PROCESS_TEXT_READONLY,true),"Choose a translator")));
            action("Translate Hindi to English online",()->link("https://translate.google.com/?sl=hi&tl=en&text="+Uri.encode(val(e))));break;}
        case "Capture":
            external("Open photo camera",MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA);
            external("Open video camera",MediaStore.INTENT_ACTION_VIDEO_CAMERA);break;
        case "Play":case "Music":
            action("Play audio with Android",()->pick("audio/*",u->view(u,"audio/*")));
            if(name.equals("Play"))action("Play video with Android",()->pick("video/*",u->view(u,"video/*")));
            else action("Read track details",()->pick("audio/*",u->work(()->track(u))));break;
        case "Beat":{
            EditText pattern=field("K kick, H hat, . rest"),tempo=field("BPM 40–240");pattern.setText("K.H.K.H.");tempo.setText("110");
            action("Render drum pattern as WAV",()->export("loop.wav","audio/wav",Core.drums(val(pattern),Integer.parseInt(val(tempo)))));break;}
        case "Voice":
            text("Use a recording app to capture sound. Choose a saved recording to share.");
            action("Record in compatible app",()->request(new Intent(MediaStore.Audio.Media.RECORD_SOUND_ACTION),u->view(u,"audio/*")));
            action("Share recording",()->pick("audio/*",this::share));break;
        case "Cast":external("Choose a display in Android",Settings.ACTION_CAST_SETTINGS);break;
        case "Games":action("Find installed games",()->drawer(true));break;
        case "Chat":{
            EditText message=field("Message",true);
            action("Send via messaging app",()->startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT,val(message)),"Send with")));break;}
        case "Connect":external("Pair a Bluetooth device",Settings.ACTION_BLUETOOTH_SETTINGS);external("Wi-Fi networks",Settings.ACTION_WIFI_SETTINGS);break;
        case "Verify":case "Shield":{
            EditText expected=field("Expected SHA-256 (optional)");
            action("Hash and compare a file",()->pick("*/*",u->{String check=val(expected).trim();work(()->{
                String h=digest(u);return (check.isEmpty()?"SHA-256":check.equalsIgnoreCase(h)?"Digest matches":"Mismatch")+"\n"+h;
            });}));
            if(name.equals("Shield"))external("Android security settings",Settings.ACTION_SECURITY_SETTINGS);break;}
        case "Space":space();break;
        case "Download":case "API":case "Browser":network(name);break;
        case "Meet":{
            EditText room=field("Meeting link (HTTPS)");
            action("Join using Android",()->link(val(room)));
            action("Create random Jitsi link",()->room.setText("https://meet.jit.si/mallow-"+UUID.randomUUID()));
            text("Hosting may require a Jitsi account. Share the link privately.");break;}
        case "Remote":{
            text("Only connect to a computer you own or are authorized to access.");
            EditText host=field("Authorized host name or IPv4 address");
            action("Open in an RDP client",()->{
                if(!val(host).matches("[a-zA-Z0-9.-]{1,253}"))throw new IOException("Invalid host");
                startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse("rdp://"+val(host))));
            });
            action("Chrome Remote Desktop online",()->link("https://remotedesktop.google.com/access"));break;}
        case "Sync":case "Auto":case "Rescue":case "Explorer":files(name);break;
        case "Terminal":case "Lab":case "DB":case "Web":case "XRay":case "AI":case "VM":develop(name);break;
        case "Vault":vault();break;
        case "Undo":case "Fix":case "Backup":case "Monitor":case "Privacy":case "Store":case "Settings":system(name);break;
        default:throw new IllegalArgumentException(name);
        }
    }
    void document(String body)throws Exception{
        if(body.trim().isEmpty()||body.length()>25000)throw new IOException("Enter 1–25000 characters");
        TextPaint ink=new TextPaint(Paint.ANTI_ALIAS_FLAG);ink.setColor(Color.BLACK);ink.setTextSize(13);
        StaticLayout layout=StaticLayout.Builder.obtain(body,0,body.length(),ink,515).build();
        PdfDocument pdf=new PdfDocument();
        try{
            int start=0,number=1;
            while(start<layout.getLineCount()){
                int top=layout.getLineTop(start),end=start+1;
                while(end<layout.getLineCount()&&layout.getLineBottom(end)-top<=762)end++;
                PdfDocument.Page sheet=pdf.startPage(new PdfDocument.PageInfo.Builder(595,842,number++).create());
                Canvas canvas=sheet.getCanvas();canvas.translate(40,40-top);
                canvas.clipRect(0,top,515,layout.getLineTop(end));
                layout.draw(canvas);pdf.finishPage(sheet);start=end;
            }
            ByteArrayOutputStream out=new ByteArrayOutputStream();pdf.writeTo(out);
            export("Document.pdf","application/pdf",out.toByteArray());
        }finally{pdf.close();}
    }
    void pdfView(){
        text("View PDFs using Android’s page renderer. Select a local file.");
        ImageView pageImage=new ImageView(this);pageImage.setAdjustViewBounds(true);
        Uri[] doc={null};int[] index={0};
        Action draw=()->{
            if(doc[0]==null)throw new IOException("Select a PDF first");
            try(ParcelFileDescriptor fd=getContentResolver().openFileDescriptor(doc[0],"r");
                PdfRenderer r=new PdfRenderer(fd)){
                index[0]=Math.max(0,Math.min(index[0],r.getPageCount()-1));
                try(PdfRenderer.Page p=r.openPage(index[0])){
                    float scale=1600f/Math.max(p.getWidth(),p.getHeight());
                    Bitmap b=Bitmap.createBitmap(Math.max(1,(int)(p.getWidth()*scale)),Math.max(1,(int)(p.getHeight()*scale)),Bitmap.Config.ARGB_8888);
                    b.eraseColor(Color.WHITE);p.render(b,null,null,PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY);
                    pageImage.setImageBitmap(b);show("Page "+(index[0]+1)+" of "+r.getPageCount());
                }
            }
        };
        action("Choose PDF",()->pick("application/pdf",u->{doc[0]=u;index[0]=0;draw.go();}));
        action("Previous",()->{index[0]--;draw.go();});action("Next",()->{index[0]++;draw.go();});add(pageImage,-2);
    }
    void board(){
        Bitmap b=Bitmap.createBitmap(900,1100,Bitmap.Config.ARGB_8888);b.eraseColor(Color.WHITE);
        Canvas canvas=new Canvas(b);Paint pen=new Paint(Paint.ANTI_ALIAS_FLAG);pen.setColor(purple);
        pen.setStrokeWidth(9);pen.setStrokeCap(Paint.Cap.ROUND);
        ImageView view=new ImageView(this);view.setImageBitmap(b);view.setScaleType(ImageView.ScaleType.FIT_XY);
        float[] last=new float[2];
        view.setOnTouchListener((v,e)->{
            v.getParent().requestDisallowInterceptTouchEvent(true);
            float x=e.getX()*900/v.getWidth(),y=e.getY()*1100/v.getHeight();
            if(e.getAction()==MotionEvent.ACTION_DOWN)canvas.drawPoint(x,y,pen);
            else if(e.getAction()==MotionEvent.ACTION_MOVE)canvas.drawLine(last[0],last[1],x,y,pen);
            last[0]=x;last[1]=y;view.invalidate();return true;
        });
        text("Draw on the white canvas. Export before leaving.");
        add(view,dp(385));
        action("Switch pen color",()->pen.setColor(pen.getColor()==purple?0xff057b76:purple));
        action("Export PNG",()->bitmapExport(b,false));
        action("Clear drawing",()->new AlertDialog.Builder(this).setMessage("Erase the entire drawing?").setNegativeButton("Cancel",null)
            .setPositiveButton("Erase",(d,i)->{b.eraseColor(Color.WHITE);view.invalidate();}).show());
    }
    void bitmapExport(Bitmap b,boolean jpg)throws Exception{
        ByteArrayOutputStream data=new ByteArrayOutputStream();
        if(!b.compress(jpg?Bitmap.CompressFormat.JPEG:Bitmap.CompressFormat.PNG,93,data))throw new IOException("Image export failed");
        export(jpg?"Mallow.jpg":"Mallow.png",jpg?"image/jpeg":"image/png",data.toByteArray());
    }
    Bitmap loadImage(Uri u)throws Exception{
        BitmapFactory.Options opt=new BitmapFactory.Options();opt.inJustDecodeBounds=true;
        try(InputStream in=stream(u)){BitmapFactory.decodeStream(in,null,opt);}
        if(opt.outWidth<=0||opt.outHeight<=0)throw new IOException("Unsupported image");
        opt.inJustDecodeBounds=false;opt.inSampleSize=1;
        while(Math.max(opt.outWidth,opt.outHeight)/opt.inSampleSize>1800)opt.inSampleSize*=2;
        try(InputStream in=stream(u)){
            Bitmap b=BitmapFactory.decodeStream(in,null,opt);
            if(b==null)throw new IOException("Image could not be decoded");
            return b;
        }
    }
    void imageTool(String name){
        Bitmap[] image={null};
        ImageView preview=new ImageView(this);preview.setAdjustViewBounds(true);
        text("Large images are reduced to at most 1800 px. Export to a new file. Check orientation before saving.");
        if(name.equals("Scan"))external("Take a document photo first",MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA);
        action("Choose image",()->pick("image/*",u->{
            image[0]=loadImage(u);preview.setImageBitmap(image[0]);
        }));
        add(preview,dp(240));
        Action require=()->{if(image[0]==null)throw new IOException("Choose an image first");};
        action("Rotate 90°",()->{
            require.go();Bitmap b=image[0];Matrix m=new Matrix();m.postRotate(90);
            image[0]=Bitmap.createBitmap(b,0,0,b.getWidth(),b.getHeight(),m,true);preview.setImageBitmap(image[0]);
        });
        if(name.equals("Studio"))action("Center crop to square",()->{
            require.go();Bitmap b=image[0];int s=Math.min(b.getWidth(),b.getHeight());
            image[0]=Bitmap.createBitmap(b,(b.getWidth()-s)/2,(b.getHeight()-s)/2,s,s);preview.setImageBitmap(image[0]);
        });
        action("Grayscale",()->{
            require.go();Bitmap b=image[0],gray=Bitmap.createBitmap(b.getWidth(),b.getHeight(),Bitmap.Config.ARGB_8888);
            Paint p=new Paint();ColorMatrix m=new ColorMatrix();m.setSaturation(0);
            p.setColorFilter(new ColorMatrixColorFilter(m));new Canvas(gray).drawBitmap(b,0,0,p);image[0]=gray;preview.setImageBitmap(gray);
        });
        if(name.equals("Scan"))action("Save as PDF",()->{
            require.go();Bitmap b=image[0];
            PdfDocument pdf=new PdfDocument();try{
                PdfDocument.Page p=pdf.startPage(new PdfDocument.PageInfo.Builder(b.getWidth(),b.getHeight(),1).create());
                p.getCanvas().drawBitmap(b,0,0,null);pdf.finishPage(p);ByteArrayOutputStream data=new ByteArrayOutputStream();
                pdf.writeTo(data);export("Scan.pdf","application/pdf",data.toByteArray());
            }finally{pdf.close();}
        });
        action("Export PNG",()->{require.go();bitmapExport(image[0],false);});
        action("Export JPEG",()->{require.go();bitmapExport(image[0],true);});
    }
    String track(Uri u)throws Exception{
        MediaMetadataRetriever r=new MediaMetadataRetriever();
        try{r.setDataSource(this,u);
            return "Title  "+r.extractMetadata(MediaMetadataRetriever.METADATA_KEY_TITLE)+"\nArtist  "+
                r.extractMetadata(MediaMetadataRetriever.METADATA_KEY_ARTIST)+"\nDuration (ms)  "+
                r.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION);
        }finally{r.release();}
    }
    void link(String raw)throws Exception{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(Core.https(raw))));}
    void network(String name){
        EditText url=field(name.equals("Browser")?"Search or HTTPS website":"https://example.org/");
        if(name.equals("Browser")){
            text("DuckDuckGo search. This reader accepts HTTPS only, with scripts and file access off. Use your regular browser for interactive sites.");
            action("Search or open",()->{
                String target=Core.search(val(url));
                if(browser==null){
                    browser=new WebView(this);WebSettings settings=browser.getSettings();
                    settings.setAllowFileAccess(false);settings.setAllowContentAccess(false);settings.setJavaScriptEnabled(false);
                    settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
                    browser.setWebViewClient(new WebViewClient(){
                        @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){
                            return !"https".equalsIgnoreCase(r.getUrl().getScheme());
                        }
                        @Override public void onPageStarted(WebView v,String address,Bitmap icon){url.setText(address);}
                    });
                    add(browser,dp(530));
                }
                browser.loadUrl(target);
            });
            action("Use system browser",()->link(Core.search(val(url))));
            action("Bookmark address",()->{
                String target=Core.search(val(url));Set<String> set=new TreeSet<>(prefs.getStringSet("links",Collections.emptySet()));
                set.add(target);prefs.edit().putStringSet("links",set).apply();show("Saved locally.");
            });
            action("Bookmarks",()->{
                String[] items=prefs.getStringSet("links",Collections.emptySet()).toArray(new String[0]);
                if(items.length==0)show("No bookmarks");
                else new AlertDialog.Builder(this).setItems(items,(d,i)->url.setText(items[i])).show();
            });
        }else if(name.equals("Download")){
            text("Android Download Manager will handle the transfer and show status.");
            action("Queue HTTPS download",()->{
                if(Build.VERSION.SDK_INT<29){link(val(url));return;}
                DownloadManager.Request r=new DownloadManager.Request(Uri.parse(Core.https(val(url))));
                r.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                r.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS,"Mallow-"+System.currentTimeMillis()+".bin");
                show("Queued download "+((DownloadManager)getSystemService(DOWNLOAD_SERVICE)).enqueue(r));
            });
            external("Android downloads",DownloadManager.ACTION_VIEW_DOWNLOADS);
        }else{
            text("Sends to the URL you enter. Redirects are disabled. Response limit 256 KiB.");
            EditText body=field("JSON object for POST",true);
            for(String method:new String[]{"GET","POST"})action("Send "+method,()->{
                URL endpoint=new URL(Core.https(val(url)));byte[] data=method.equals("POST")?new JSONObject(val(body)).toString().getBytes(StandardCharsets.UTF_8):null;
                work(()->{
                    HttpURLConnection c=(HttpURLConnection)endpoint.openConnection();
                    try{
                        c.setInstanceFollowRedirects(false);c.setConnectTimeout(12000);c.setReadTimeout(12000);c.setRequestMethod(method);
                        if(data!=null){c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json");try(OutputStream out=c.getOutputStream()){out.write(data);}}
                        int code=c.getResponseCode();
                        try(InputStream in=code>=400?c.getErrorStream():c.getInputStream()){
                            return "HTTP "+code+"\n"+(in==null?"":new String(Core.read(in,262144),StandardCharsets.UTF_8));
                        }
                    }finally{c.disconnect();}
                });
            });
        }
    }
    void space(){
        File folder=new File(getFilesDir(),"space");folder.mkdirs();
        text("Private local copies, up to 8 MiB each. Uninstalling clears these files.");
        action("Import a file",()->pick("*/*",u->{
            byte[] data=read(u,8*1024*1024);
            File f=new File(folder,"Copy-"+System.currentTimeMillis());
            try(FileOutputStream out=new FileOutputStream(f)){out.write(data);}
            open(current);
        }));
        File[] files=folder.listFiles();
        if(files!=null)for(File f:files)action(f.getName()+"  ·  "+f.length()+" B",()->new AlertDialog.Builder(this)
            .setTitle("Local copy").setItems(new String[]{"Export","Delete…"},(d,i)->{
                if(i==0)safe(()->export(f.getName(),"application/octet-stream",java.nio.file.Files.readAllBytes(f.toPath())));
                else new AlertDialog.Builder(this).setMessage("Delete this local copy?").setNegativeButton("Cancel",null)
                    .setPositiveButton("Delete",(dialog,k)->{if(f.delete())open(current);else show("Could not delete");}).show();
            }).show());
    }
    void files(String name){
        if(name.equals("Sync")){
            text("Compare two files by SHA-256 before making a manual copy.");
            action("Choose two files to compare",()->pick("*/*",a->pick("*/*",b->work(()->digest(a).equals(digest(b))?"Identical contents":"Different contents"))));
        }
        if(name.equals("Explorer")){
            action("Inspect file name and size",()->pick("*/*",u->{
                try(Cursor c=getContentResolver().query(u,new String[]{OpenableColumns.DISPLAY_NAME,OpenableColumns.SIZE},null,null,null)){
                    if(c==null||!c.moveToFirst())throw new IOException("File details unavailable");
                    show(c.getString(0)+"\n"+(c.isNull(1)?"Unknown size":c.getLong(1)+" bytes"));
                }
            }));
            action("Browse and open",()->pick("*/*",u->view(u,getContentResolver().getType(u))));
            action("Share a file",()->pick("*/*",this::share));
        }
        if(name.equals("Rescue"))text("Copy a file you can still read. Cannot recover deleted files or repair a disk.");
        text("Copy limit 8 MiB. Choose a fresh destination in the system picker.");
        action(name.equals("Auto")?"Preview copy workflow":"Copy selected file",()->pick("*/*",u->{
            byte[] data=read(u,8388608);
            if(name.equals("Auto"))new AlertDialog.Builder(this).setMessage("Copy "+data.length+" bytes to a new destination?").setNegativeButton("Cancel",null)
                .setPositiveButton("Choose destination",(d,i)->safe(()->export("Copy","application/octet-stream",data))).show();
            else export("Copy","application/octet-stream",data);
        }));
    }
    SQLiteDatabase db;
    SQLiteDatabase database(){
        if(db==null||!db.isOpen()){
            db=openOrCreateDatabase("snippets.db",MODE_PRIVATE,null);
            db.execSQL("CREATE TABLE IF NOT EXISTS snippets(id INTEGER PRIMARY KEY,body TEXT NOT NULL)");
        }
        return db;
    }
    void develop(String name){
        switch(name){
        case "Terminal":{
            text("Read-only commands in the app sandbox. Allowed commands are pwd, id, date, uname and ls.");
            EditText cmd=field("Command");
            action("Run",()->{
                String c=val(cmd).trim();
                if(!Arrays.asList("pwd","id","date","uname","ls").contains(c))throw new IOException("Choose an allowed command");
                work(()->{
                    java.lang.Process p=new ProcessBuilder("/system/bin/"+c).directory(getFilesDir()).redirectErrorStream(true).start();
                    try(InputStream in=p.getInputStream()){return new String(Core.read(in,65536),StandardCharsets.UTF_8)+"\nExit "+p.waitFor();}
                });
            });break;}
        case "Lab":{
            text("Linux permissions exercise. Give the owner read and write access and everyone else no access. Read = 4, write = 2, execute = 1.");
            EditText e=field("Three octal digits");
            action("Test on a disposable file",()->{
                String mode=val(e);
                if(!mode.matches("[0-7]{3}"))throw new IOException("Three digits from 0 to 7 required");
                File f=File.createTempFile("lab","tmp",getCacheDir());
                try{android.system.Os.chmod(f.getPath(),Integer.parseInt(mode,8));
                    int actual=android.system.Os.stat(f.getPath()).st_mode&0777;
                    show(Integer.toOctalString(actual)+(actual==0600?" · Correct":" · Try again"));
                }finally{f.delete();}
            });break;}
        case "DB":{
            EditText entry=field("Text snippet");
            action("Insert into local SQLite",()->{
                if(val(entry).isEmpty())throw new IOException("Enter text");
                database().execSQL("INSERT INTO snippets(body) VALUES(?)",new Object[]{val(entry)});entry.setText("");show("Saved to snippets.");
            });
            action("Read latest 50 rows",()->{
                StringBuilder rows=new StringBuilder();
                try(Cursor c=database().rawQuery("SELECT id,body FROM snippets ORDER BY id DESC LIMIT 50",null)){
                    while(c.moveToNext())rows.append(c.getLong(0)).append("   ").append(c.getString(1)).append('\n');
                }show(rows.length()>0?rows.toString():"No rows yet.");
            });break;}
        case "Web":{
            EditText html=field("HTML",true);html.setText("<h1>Hello, Mallow</h1>");
            action("Preview offline without JavaScript",()->{
                releaseBrowser();browser=new WebView(this);browser.getSettings().setBlockNetworkLoads(true);
                browser.getSettings().setAllowFileAccess(false);browser.getSettings().setAllowContentAccess(false);
                browser.setWebViewClient(new WebViewClient(){public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}});
                add(browser,dp(320));browser.loadDataWithBaseURL(null,val(html),"text/html","UTF-8",null);
            });
            action("Export HTML",()->export("index.html","text/html",val(html).getBytes(StandardCharsets.UTF_8)));break;}
        case "XRay":
            action("Inspect this app’s threads",()->{
                StringBuilder out=new StringBuilder("PID "+android.os.Process.myPid()+"\n");
                for(Thread t:Thread.getAllStackTraces().keySet())out.append(t.getName()).append("  ").append(t.getState()).append('\n');
                show(out.toString());
            });break;
        case "AI":{
            text("Local sentence retrieval by word overlap. No generative model is bundled. The assistant button opens your configured external assistant.");
            EditText document=field("Paste document",true),query=field("Question or keywords");
            action("Find closest sentence",()->show(Core.rank(val(document),val(query))));
            external("Open Android assistant",Intent.ACTION_ASSIST);break;}
        case "VM":
            text("Inspect QCOW2 virtual disk headers only. This app does not run a virtual machine.");
            action("Inspect disk header",()->pick("*/*",u->work(()->{
                byte[] data=new byte[32];try(DataInputStream in=new DataInputStream(stream(u))){in.readFully(data);}
                return Core.inspect(data);
            })));break;
        }
    }
    void vault(){
        text("One encrypted note using Android Keystore. Uninstalling permanently removes the key. Keep an independent backup. Experimental, use test data.");
        EditText secret=field("Private text",true);
        secret.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_PASSWORD|InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        secret.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS);
        action("Save or replace encrypted note",()->{
            KeyStore ks=KeyStore.getInstance("AndroidKeyStore");ks.load(null);
            String key="MallowNote1";
            if(!ks.containsAlias(key)){
                KeyGenerator kg=KeyGenerator.getInstance("AES","AndroidKeyStore");
                kg.init(new KeyGenParameterSpec.Builder(key,KeyProperties.PURPOSE_ENCRYPT|KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build());
                kg.generateKey();
            }
            Cipher cipher=Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(Cipher.ENCRYPT_MODE,ks.getKey(key,null));
            byte[] enc=cipher.doFinal(val(secret).getBytes(StandardCharsets.UTF_8));
            prefs.edit().putString("iv",Base64.getEncoder().encodeToString(cipher.getIV())).putString("cipher",Base64.getEncoder().encodeToString(enc)).apply();
            secret.setText("");show("Encrypted on this device.");
        });
        action("Decrypt and reveal on this unlocked phone",()->{
            if(!prefs.contains("cipher"))throw new IOException("No encrypted note");
            KeyStore ks=KeyStore.getInstance("AndroidKeyStore");ks.load(null);
            Cipher cipher=Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(Cipher.DECRYPT_MODE,ks.getKey("MallowNote1",null),new GCMParameterSpec(128,Base64.getDecoder().decode(prefs.getString("iv",""))));
            show(new String(cipher.doFinal(Base64.getDecoder().decode(prefs.getString("cipher",""))),StandardCharsets.UTF_8));
            output.setTextIsSelectable(false);
        });
    }
    @Override protected void onStop(){
        if(current>=0&&Core.names[current].equals("Vault"))home();
        if(db!=null){db.close();db=null;}
        super.onStop();
    }
    void system(String name){
        switch(name){
        case "Undo":
            text("Previous saved Notes version");
            text(prefs.getString("before","No earlier version."));
            action("Restore and keep current version for undo",()->{
                if(!prefs.contains("before"))throw new IOException("No earlier version.");
                saveNote(prefs.getString("before",""));open(current);
            });break;
        case "Fix":case "Monitor":
            action("Check memory and storage",()->{
                ActivityManager.MemoryInfo m=new ActivityManager.MemoryInfo();
                ((ActivityManager)getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(m);
                long free=getFilesDir().getUsableSpace()/1048576;
                show("Available RAM  "+m.availMem/1048576+" MiB of "+m.totalMem/1048576+" MiB\nFree storage  "+free+" MiB\n"+
                    (m.lowMemory?"Low memory reported. Close unused apps.":"Android reports no low-memory warning.")+
                    (free<500?"\nFree storage before downloading large files.":""));
            });
            if(name.equals("Fix"))external("Review Android storage",Settings.ACTION_INTERNAL_STORAGE_SETTINGS);break;
        case "Backup":
            text("Export or restore the current plain-text note only. No encrypted notes or files are included.");
            action("Export saved note",()->saveText("Mallow-note.txt",prefs.getString("note","")));
            action("Import a text file",()->pick("text/*",u->{
                String data=new String(read(u,1048576),StandardCharsets.UTF_8);
                new AlertDialog.Builder(this).setMessage("Replace current note with "+data.length()+" characters?").setNegativeButton("Cancel",null)
                    .setPositiveButton("Restore",(d,i)->saveNote(data)).show();
            }));break;
        case "Privacy":
            text("Notes and snippets stay in this app. Online tools send your chosen requests. External apps have their own privacy policies.");
            action("Review app permissions",()->startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName()))));
            action("Clear browser bookmarks",()->{prefs.edit().remove("links").apply();show("Bookmarks cleared. WebView cookies are separate.");});break;
        case "Store":{
            EditText query=field("App name");
            action("Search Google Play",()->link("https://play.google.com/store/search?c=apps&q="+Uri.encode(val(query))));
            action("Search F-Droid",()->link("https://search.f-droid.org/?q="+Uri.encode(val(query))));break;}
        case "Settings":
            text("MallowOS Mobile · developer alpha 1. Choose your previous Home app here to switch back.");
            external("Default home app",Settings.ACTION_HOME_SETTINGS);external("Android settings",Settings.ACTION_SETTINGS);
            external("Accessibility",Settings.ACTION_ACCESSIBILITY_SETTINGS);external("Display",Settings.ACTION_DISPLAY_SETTINGS);break;
        }
    }
}
