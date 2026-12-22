"""Ajustes no projeto Android gerado pelo Capacitor: permissões, versão, ícones e splash."""
import os, re
from PIL import Image, ImageDraw

RES = 'android/app/src/main/res'
RUN = os.environ.get('RUN', '1')
# versão: o workflow lê APP_VERSION do index.html (VNAME) e calcula um versionCode que sempre cresce (VCODE)
VNAME = os.environ.get('VNAME') or ('1.5.' + RUN)
VCODE = os.environ.get('VCODE') or RUN
COR = '#7716C0'

# 1) permissão de alarme exato (concedida na instalação no Android 13+)
p = 'android/app/src/main/AndroidManifest.xml'
s = open(p, encoding='utf-8').read()
if 'USE_EXACT_ALARM' not in s:
    s = s.replace('<uses-permission android:name="android.permission.INTERNET" />',
                  '<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.USE_EXACT_ALARM" />')
    assert 'USE_EXACT_ALARM' in s, 'manifest não alterado'
# update dentro do app: permissão para abrir o instalador e FileProvider próprio (authority ${applicationId}.updates)
if 'REQUEST_INSTALL_PACKAGES' not in s:
    s = s.replace('<uses-permission android:name="android.permission.INTERNET" />',
                  '<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />')
    assert 'REQUEST_INSTALL_PACKAGES' in s, 'permissão de instalação não adicionada'
if 'UpdateFileProvider' not in s:
    prov = ('    <provider android:name="com.willian.meubolso.UpdateFileProvider" android:authorities="${applicationId}.updates" '
            'android:exported="false" android:grantUriPermissions="true">\n'
            '            <meta-data android:name="android.support.FILE_PROVIDER_PATHS" android:resource="@xml/fin_update_paths" />\n'
            '        </provider>\n    </application>')
    assert s.count('</application>') == 1, 'manifest sem </application>'
    s = s.replace('</application>', prov)
# login Google (armazenamento online): o navegador volta para com.willian.meubolso:/oauth2redirect
if 'android:scheme="com.willian.meubolso"' not in s:
    flt = ('<intent-filter>\n                <action android:name="android.intent.action.VIEW" />\n'
           '                <category android:name="android.intent.category.DEFAULT" />\n'
           '                <category android:name="android.intent.category.BROWSABLE" />\n'
           '                <data android:scheme="com.willian.meubolso" />\n            </intent-filter>\n        </activity>')
    assert s.count('</activity>') == 1, 'manifest com mais de uma activity'
    s = s.replace('</activity>', flt)
open(p, 'w', encoding='utf-8').write(s)
os.makedirs(RES + '/xml', exist_ok=True)
open(RES + '/xml/fin_update_paths.xml', 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="utf-8"?>\n<paths>\n    <cache-path name="update" path="update/" />\n</paths>\n')

# 2) versão (cada compilação tem versionCode maior, para atualizar por cima)
p = 'android/app/build.gradle'
s = open(p, encoding='utf-8').read()
s, n1 = re.subn(r'versionCode \d+', 'versionCode ' + VCODE, s)
s, n2 = re.subn(r'versionName "[^"]*"', 'versionName "' + VNAME + '"', s)
assert n1 == 1 and n2 == 1, 'build.gradle não alterado'
open(p, 'w', encoding='utf-8').write(s)

# 3) ícones
base = Image.open('icon-512.png').convert('RGBA')
fg = Image.open('icon-foreground.png').convert('RGBA')
for dens, (leg, ada) in {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}.items():
    d = f'{RES}/mipmap-{dens}'
    os.makedirs(d, exist_ok=True)
    im = base.resize((leg, leg), Image.LANCZOS)
    im.save(f'{d}/ic_launcher.png')
    m = Image.new('L', (leg, leg), 0)
    ImageDraw.Draw(m).ellipse((0, 0, leg - 1, leg - 1), fill=255)
    r = Image.new('RGBA', (leg, leg), (0, 0, 0, 0))
    r.paste(im, (0, 0), m)
    r.save(f'{d}/ic_launcher_round.png')
    fg.resize((ada, ada), Image.LANCZOS).save(f'{d}/ic_launcher_foreground.png')
open(f'{RES}/values/ic_launcher_background.xml', 'w', encoding='utf-8').write(
    f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">{COR}</color>\n</resources>\n')

# 4) tela de abertura (splash) roxa com o ícone
p = f'{RES}/values/styles.xml'
s = open(p, encoding='utf-8').read()
novo = ('<item name="windowSplashScreenBackground">@color/ic_launcher_background</item>\n'
        '        <item name="windowSplashScreenAnimatedIcon">@mipmap/ic_launcher_foreground</item>\n'
        '        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>')
s, n = re.subn(r'<item name="android:background">@drawable/splash</item>', novo, s)
assert n == 1, 'styles.xml não alterado'
open(p, 'w', encoding='utf-8').write(s)
# 5) plugin nativo: gravar backups numa pasta escolhida (Storage Access Framework)
BACKUP_PLUGIN = r'''package com.willian.meubolso;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.UriPermission;
import android.database.Cursor;
import android.net.Uri;
import android.provider.DocumentsContract;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Grava os backups numa pasta escolhida pelo usuário (Storage Access Framework). */
@CapacitorPlugin(name = "BackupFolder")
public class BackupFolderPlugin extends Plugin {
    private static final String PREFS = "backup_folder";
    private static final String KEY = "tree_uri";
    private static final int KEEP = 10;

    private SharedPreferences prefs() {
        return getContext().getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    private String folderName(Uri tree) {
        try {
            String id = DocumentsContract.getTreeDocumentId(tree);
            int i = id.indexOf(':');
            String path = i >= 0 ? id.substring(i + 1) : id;
            return path.isEmpty() ? "Armazenamento interno" : path;
        } catch (Exception e) {
            return "Pasta escolhida";
        }
    }

    @PluginMethod
    public void pick(PluginCall call) {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
        intent.addFlags(
            Intent.FLAG_GRANT_READ_URI_PERMISSION
                | Intent.FLAG_GRANT_WRITE_URI_PERMISSION
                | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION
                | Intent.FLAG_GRANT_PREFIX_URI_PERMISSION
        );
        startActivityForResult(call, intent, "pickResult");
    }

    @ActivityCallback
    private void pickResult(PluginCall call, ActivityResult result) {
        if (call == null) {
            return;
        }
        Intent data = result.getData();
        if (result.getResultCode() != Activity.RESULT_OK || data == null || data.getData() == null) {
            call.reject("cancelled");
            return;
        }
        Uri uri = data.getData();
        try {
            getContext()
                .getContentResolver()
                .takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
            prefs().edit().putString(KEY, uri.toString()).apply();
            JSObject ret = new JSObject();
            ret.put("uri", uri.toString());
            ret.put("name", folderName(uri));
            call.resolve(ret);
        } catch (Exception e) {
            call.reject("permission_failed");
        }
    }

    @PluginMethod
    public void status(PluginCall call) {
        JSObject ret = new JSObject();
        boolean ok = false;
        String name = "";
        String s = prefs().getString(KEY, null);
        if (s != null) {
            Uri u = Uri.parse(s);
            for (UriPermission p : getContext().getContentResolver().getPersistedUriPermissions()) {
                if (p.getUri().equals(u) && p.isWritePermission()) {
                    ok = true;
                    break;
                }
            }
            name = folderName(u);
        }
        ret.put("configured", ok);
        ret.put("name", name);
        call.resolve(ret);
    }

    @PluginMethod
    public void write(PluginCall call) {
        String name = call.getString("name");
        String data = call.getString("data");
        if (name == null || data == null) {
            call.reject("missing_data");
            return;
        }
        String s = prefs().getString(KEY, null);
        if (s == null) {
            call.reject("no_folder");
            return;
        }
        try {
            Uri tree = Uri.parse(s);
            ContentResolver cr = getContext().getContentResolver();
            Uri parent = DocumentsContract.buildDocumentUriUsingTree(tree, DocumentsContract.getTreeDocumentId(tree));
            Uri file = DocumentsContract.createDocument(cr, parent, "application/json", name);
            if (file == null) {
                call.reject("create_failed");
                return;
            }
            OutputStream out = cr.openOutputStream(file, "w");
            if (out == null) {
                call.reject("open_failed");
                return;
            }
            try {
                out.write(data.getBytes(StandardCharsets.UTF_8));
                out.flush();
            } finally {
                out.close();
            }
            prune(cr, tree);
            JSObject ret = new JSObject();
            ret.put("name", name);
            call.resolve(ret);
        } catch (Exception e) {
            call.reject("write_failed");
        }
    }

    /** Mantém só os KEEP backups mais recentes (nome com data e hora). */
    private void prune(ContentResolver cr, Uri tree) {
        try {
            Uri children = DocumentsContract.buildChildDocumentsUriUsingTree(tree, DocumentsContract.getTreeDocumentId(tree));
            List<String[]> items = new ArrayList<>();
            Cursor c = cr.query(
                children,
                new String[] { DocumentsContract.Document.COLUMN_DOCUMENT_ID, DocumentsContract.Document.COLUMN_DISPLAY_NAME },
                null,
                null,
                null
            );
            if (c == null) {
                return;
            }
            try {
                while (c.moveToNext()) {
                    String n = c.getString(1);
                    if (n != null && n.startsWith("meubolso-backup-") && n.endsWith(".json")) {
                        items.add(new String[] { c.getString(0), n });
                    }
                }
            } finally {
                c.close();
            }
            Collections.sort(items, (a, b) -> b[1].compareTo(a[1]));
            for (int i = KEEP; i < items.size(); i++) {
                try {
                    DocumentsContract.deleteDocument(cr, DocumentsContract.buildDocumentUriUsingTree(tree, items.get(i)[0]));
                } catch (Exception ignored) {
                    // se não conseguir apagar um arquivo antigo, segue sem erro
                }
            }
        } catch (Exception ignored) {
            // a limpeza é opcional
        }
    }
}
'''
pkg = 'android/app/src/main/java/com/willian/meubolso'
os.makedirs(pkg, exist_ok=True)
open(pkg + '/BackupFolderPlugin.java', 'w', encoding='utf-8').write(BACKUP_PLUGIN)
UPDATE_PLUGIN = r'''package com.willian.meubolso;

import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.concurrent.atomic.AtomicBoolean;

/** Atualização dentro do app: baixa o APK da Release do GitHub e abre o instalador do Android. */
@CapacitorPlugin(name = "AppUpdate")
public class UpdatePlugin extends Plugin {
    private static final int MIN_SIZE = 500000;
    private static final AtomicBoolean BUSY = new AtomicBoolean(false);

    @PluginMethod
    public void info(PluginCall call) {
        try {
            Context c = getContext();
            PackageInfo pi = c.getPackageManager().getPackageInfo(c.getPackageName(), 0);
            long code = Build.VERSION.SDK_INT >= 28 ? pi.getLongVersionCode() : pi.versionCode;
            JSObject r = new JSObject();
            r.put("versionCode", code);
            r.put("versionName", pi.versionName);
            call.resolve(r);
        } catch (Exception e) {
            call.reject("info_failed");
        }
    }

    @PluginMethod
    public void install(PluginCall call) {
        final String url = call.getString("url");
        if (url == null || !url.startsWith("https://")) {
            call.reject("not_https");
            return;
        }
        Context c = getContext();
        if (Build.VERSION.SDK_INT >= 26 && !c.getPackageManager().canRequestPackageInstalls()) {
            try {
                Intent i = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + c.getPackageName()));
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                c.startActivity(i);
            } catch (Exception ignored) {
                // se a tela de ajustes não abrir, o app já explica o que fazer
            }
            JSObject r = new JSObject();
            r.put("status", "need_permission");
            call.resolve(r);
            return;
        }
        if (!BUSY.compareAndSet(false, true)) {
            call.reject("busy");
            return;
        }
        new Thread(() -> download(call, url)).start();
    }

    /** Apaga o APK baixado (cache/update). Chamado quando o app abre; o Android não deixa apagar durante a instalação. */
    @PluginMethod
    public void updateCleanup(PluginCall call) {
        JSObject r = new JSObject();
        if (BUSY.get()) {
            r.put("status", "busy");
            call.resolve(r);
            return;
        }
        int n = 0;
        File[] files = new File(getContext().getCacheDir(), "update").listFiles();
        if (files != null) {
            for (File f : files) {
                if (f.delete()) {
                    n++;
                }
            }
        }
        r.put("status", "ok");
        r.put("deleted", n);
        call.resolve(r);
    }

    private void download(PluginCall call, String url) {
        HttpURLConnection conn = null;
        try {
            Context c = getContext();
            File dir = new File(c.getCacheDir(), "update");
            if (!dir.exists() && !dir.mkdirs()) {
                call.reject("no_cache_dir");
                return;
            }
            File[] old = dir.listFiles();
            if (old != null) {
                for (File f : old) {
                    f.delete();
                }
            }
            File out = new File(dir, "FinancasPessoais.apk");

            String cur = url;
            for (int hop = 0; hop < 8; hop++) {
                if (!cur.startsWith("https://")) {
                    call.reject("not_https");
                    return;
                }
                conn = (HttpURLConnection) new URL(cur).openConnection();
                conn.setInstanceFollowRedirects(false);
                conn.setConnectTimeout(20000);
                conn.setReadTimeout(30000);
                conn.setRequestProperty("User-Agent", "FinancasPessoais");
                int code = conn.getResponseCode();
                if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                    String loc = conn.getHeaderField("Location");
                    conn.disconnect();
                    conn = null;
                    if (loc == null) {
                        call.reject("redirect_without_location");
                        return;
                    }
                    cur = new URL(new URL(cur), loc).toString();
                    continue;
                }
                if (code != 200) {
                    call.reject("http_" + code);
                    return;
                }
                break;
            }
            if (conn == null) {
                call.reject("too_many_redirects");
                return;
            }

            long total = conn.getContentLengthLong();
            long done = 0;
            long lastEmit = 0;
            try (InputStream in = conn.getInputStream(); OutputStream os = new FileOutputStream(out)) {
                byte[] buf = new byte[32768];
                int n;
                while ((n = in.read(buf)) > 0) {
                    os.write(buf, 0, n);
                    done += n;
                    long now = System.currentTimeMillis();
                    if (now - lastEmit > 250) {
                        lastEmit = now;
                        emit(done, total);
                    }
                }
                os.flush();
            }
            emit(done, total);

            if (out.length() < MIN_SIZE || (total > 0 && out.length() != total)) {
                out.delete();
                call.reject("incomplete_download");
                return;
            }
            PackageManager pm = c.getPackageManager();
            PackageInfo ai = pm.getPackageArchiveInfo(out.getAbsolutePath(), 0);
            if (ai == null) {
                out.delete();
                call.reject("invalid_apk");
                return;
            }
            if (!c.getPackageName().equals(ai.packageName)) {
                out.delete();
                call.reject("wrong_package");
                return;
            }

            Uri uri = FileProvider.getUriForFile(c, c.getPackageName() + ".updates", out);
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(uri, "application/vnd.android.package-archive");
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            c.startActivity(i);
            JSObject r = new JSObject();
            r.put("status", "installing");
            call.resolve(r);
        } catch (Exception e) {
            String m = e.getMessage();
            call.reject(e.getClass().getSimpleName() + (m == null ? "" : ": " + m));
        } finally {
            if (conn != null) {
                conn.disconnect();
            }
            BUSY.set(false);
        }
    }

    private void emit(long done, long total) {
        JSObject p = new JSObject();
        p.put("done", done);
        p.put("total", total);
        notifyListeners("updateProgress", p);
    }
}
'''
DRIVE_PLUGIN = '''package com.willian.meubolso;

import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.util.Base64;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.security.MessageDigest;
import java.security.SecureRandom;
import org.json.JSONObject;

/** Login Google (OAuth 2.0 + PKCE) pelo navegador do aparelho; guarda o refresh token só neste app. */
@CapacitorPlugin(name = "DriveAuth")
public class DriveAuthPlugin extends Plugin {
    static final String REDIR = "com.willian.meubolso:/oauth2redirect";
    static final String SCOPE = "https://www.googleapis.com/auth/drive.file";
    static DriveAuthPlugin inst;

    @Override
    public void load() { inst = this; }

    static SharedPreferences sp(Context c) { return c.getSharedPreferences("drive_auth", Context.MODE_PRIVATE); }

    private static String enc(String s) {
        try { return URLEncoder.encode(s, "UTF-8"); } catch (Exception e) { return s; }
    }

    private static String b64u(byte[] b) {
        return Base64.encodeToString(b, Base64.URL_SAFE | Base64.NO_PADDING | Base64.NO_WRAP);
    }

    /** POST de formulário; devolve o JSON (mesmo em erro 4xx) ou lança IOException se não houver rede. */
    private static JSONObject post(String body) throws Exception {
        HttpURLConnection h = (HttpURLConnection) new URL("https://oauth2.googleapis.com/token").openConnection();
        h.setConnectTimeout(15000);
        h.setReadTimeout(20000);
        h.setRequestMethod("POST");
        h.setDoOutput(true);
        h.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
        try (OutputStream o = h.getOutputStream()) { o.write(body.getBytes("UTF-8")); }
        int code = h.getResponseCode();
        InputStream in = code >= 400 ? h.getErrorStream() : h.getInputStream();
        StringBuilder sb = new StringBuilder();
        if (in != null) {
            byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) > 0) sb.append(new String(buf, 0, n, "UTF-8"));
        }
        JSONObject j;
        try { j = new JSONObject(sb.toString()); } catch (Exception e) { j = new JSONObject(); }
        j.put("_http", code);
        return j;
    }

    @PluginMethod
    public void login(PluginCall call) {
        String cid = call.getString("clientId");
        if (cid == null || cid.trim().isEmpty()) { call.reject("clientId"); return; }
        try {
            byte[] r = new byte[48];
            new SecureRandom().nextBytes(r);
            String ver = b64u(r);
            String chal = b64u(MessageDigest.getInstance("SHA-256").digest(ver.getBytes("US-ASCII")));
            byte[] s = new byte[16];
            new SecureRandom().nextBytes(s);
            String state = b64u(s);
            sp(getContext()).edit().putString("cid", cid.trim()).putString("ver", ver).putString("state", state)
                    .remove("err").apply();
            String url = "https://accounts.google.com/o/oauth2/v2/auth?client_id=" + enc(cid.trim())
                    + "&redirect_uri=" + enc(REDIR) + "&response_type=code&scope=" + enc(SCOPE)
                    + "&code_challenge=" + chal + "&code_challenge_method=S256&state=" + state
                    + "&access_type=offline&prompt=consent";
            Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
            call.resolve();
        } catch (Exception e) {
            call.reject(String.valueOf(e.getMessage()));
        }
    }

    /** Chamado pela MainActivity quando o navegador volta para com.willian.meubolso:/oauth2redirect. */
    static void handle(final Context c, final Uri u) {
        if (u == null || !"com.willian.meubolso".equals(u.getScheme())) return;
        final SharedPreferences p = sp(c);
        final String state = u.getQueryParameter("state"), code = u.getQueryParameter("code"),
                error = u.getQueryParameter("error");
        if (state == null || !state.equals(p.getString("state", null))) return;
        p.edit().remove("state").apply();
        if (code == null) {
            p.edit().putString("err", error == null ? "cancelado" : error).apply();
            notifyAuth();
            return;
        }
        new Thread(() -> {
            try {
                JSONObject j = post("grant_type=authorization_code&code=" + enc(code) + "&client_id="
                        + enc(p.getString("cid", "")) + "&code_verifier=" + enc(p.getString("ver", ""))
                        + "&redirect_uri=" + enc(REDIR));
                if (j.has("access_token")) {
                    SharedPreferences.Editor e = p.edit().remove("err").remove("ver");
                    e.putString("at", j.getString("access_token"));
                    e.putLong("exp", System.currentTimeMillis() + j.optLong("expires_in", 3000) * 1000L);
                    if (j.has("refresh_token")) e.putString("rt", j.getString("refresh_token"));
                    e.apply();
                } else {
                    p.edit().putString("err", j.optString("error", "http_" + j.optInt("_http"))).apply();
                }
            } catch (Exception ex) {
                p.edit().putString("err", "rede").apply();
            }
            notifyAuth();
        }).start();
    }

    static void notifyAuth() {
        if (inst != null) inst.notifyListeners("driveAuth", new JSObject());
    }

    @PluginMethod
    public void status(PluginCall call) {
        SharedPreferences p = sp(getContext());
        JSObject o = new JSObject();
        o.put("login", p.getString("rt", null) != null);
        o.put("err", p.getString("err", ""));
        o.put("clientId", p.getString("cid", ""));
        p.edit().remove("err").apply();
        call.resolve(o);
    }

    /** Access token válido (renova com o refresh token quando preciso). */
    @PluginMethod
    public void token(final PluginCall call) {
        final SharedPreferences p = sp(getContext());
        new Thread(() -> {
            JSObject o = new JSObject();
            String rt = p.getString("rt", null);
            if (rt == null) { o.put("login", false); call.resolve(o); return; }
            String at = p.getString("at", null);
            if (at != null && p.getLong("exp", 0) - 60000 > System.currentTimeMillis()) {
                o.put("login", true);
                o.put("token", at);
                call.resolve(o);
                return;
            }
            try {
                JSONObject j = post("grant_type=refresh_token&refresh_token=" + enc(rt) + "&client_id="
                        + enc(p.getString("cid", "")));
                if (j.has("access_token")) {
                    p.edit().putString("at", j.getString("access_token"))
                            .putLong("exp", System.currentTimeMillis() + j.optLong("expires_in", 3000) * 1000L).apply();
                    o.put("login", true);
                    o.put("token", j.getString("access_token"));
                } else if ("invalid_grant".equals(j.optString("error")) || "invalid_client".equals(j.optString("error"))
                        || "unauthorized_client".equals(j.optString("error"))) {
                    p.edit().remove("rt").remove("at").remove("exp").apply();
                    o.put("login", false);
                    o.put("expired", true);
                } else {
                    o.put("login", true);
                    o.put("offline", true);
                }
            } catch (Exception e) {
                o.put("login", true);
                o.put("offline", true);
            }
            call.resolve(o);
        }).start();
    }

    @PluginMethod
    public void logout(PluginCall call) {
        sp(getContext()).edit().remove("rt").remove("at").remove("exp").remove("err").apply();
        call.resolve();
    }
}
'''
BARS_PLUGIN = '''package com.willian.meubolso;

import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;
import android.view.Window;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/** Pinta a faixa atrás da barra de status (cor do app) e atrás da barra de baixo (fundo da tela). */
@CapacitorPlugin(name = "Bars")
public class BarsPlugin extends Plugin {
    static int topColor = 0xFF820AD1;
    static int bottomColor = 0xFFF4F3F6;
    static int topInset = 0;

    static class Bg extends Drawable {
        private final Paint paint = new Paint();
        @Override public void draw(Canvas c) {
            Rect r = getBounds();
            paint.setColor(bottomColor);
            c.drawRect(r, paint);
            paint.setColor(topColor);
            c.drawRect(r.left, r.top, r.right, r.top + topInset, paint);
        }
        @Override public void setAlpha(int a) {}
        @Override public void setColorFilter(ColorFilter f) {}
        @Override public int getOpacity() { return PixelFormat.OPAQUE; }
    }

    static final Bg BG = new Bg();

    static void setTopInset(int px) {
        topInset = px;
        BG.invalidateSelf();
    }

    static boolean isLight(int c) {
        double l = (0.299 * Color.red(c) + 0.587 * Color.green(c) + 0.114 * Color.blue(c)) / 255.0;
        return l > 0.6;
    }

    @PluginMethod
    public void set(final PluginCall call) {
        final String t = call.getString("top");
        final String b = call.getString("bottom");
        final int top;
        final int bot;
        try {
            top = Color.parseColor(t);
            bot = Color.parseColor(b);
        } catch (Exception e) {
            call.reject("cor inválida");
            return;
        }
        getActivity().runOnUiThread(new Runnable() {
            @Override public void run() {
                topColor = top;
                bottomColor = bot;
                BG.invalidateSelf();
                Window w = getActivity().getWindow();
                WindowInsetsControllerCompat ctl = WindowCompat.getInsetsController(w, w.getDecorView());
                if (ctl != null) {
                    ctl.setAppearanceLightStatusBars(isLight(top));
                    ctl.setAppearanceLightNavigationBars(isLight(bot));
                }
                call.resolve();
            }
        });
    }
}
'''
open(pkg + '/UpdatePlugin.java', 'w', encoding='utf-8').write(UPDATE_PLUGIN)
open(pkg + '/BarsPlugin.java', 'w', encoding='utf-8').write(BARS_PLUGIN)
open(pkg + '/DriveAuthPlugin.java', 'w', encoding='utf-8').write(DRIVE_PLUGIN)
open(pkg + '/UpdateFileProvider.java', 'w', encoding='utf-8').write('''package com.willian.meubolso;

/** FileProvider próprio do update (o do Capacitor já usa outra authority). */
public class UpdateFileProvider extends androidx.core.content.FileProvider {}
''')
open(pkg + '/MainActivity.java', 'w', encoding='utf-8').write('''package com.willian.meubolso;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(BackupFolderPlugin.class);
        registerPlugin(UpdatePlugin.class);
        registerPlugin(BarsPlugin.class);
        registerPlugin(DriveAuthPlugin.class);
        super.onCreate(savedInstanceState);
        // O app não pode ficar por baixo das barras do sistema (status, navegação, barra de tarefas do tablet).
        // O Android 15+ força tela inteira; aqui o conteúdo recebe o recuo das barras e do teclado.
        getWindow().getDecorView().setBackgroundColor(0xFF820AD1);
        final View root = findViewById(android.R.id.content);
        root.setBackground(BarsPlugin.BG);
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets b = insets.getInsets(WindowInsetsCompat.Type.systemBars()
                    | WindowInsetsCompat.Type.displayCutout()
                    | WindowInsetsCompat.Type.ime());
            v.setPadding(b.left, b.top, b.right, b.bottom);
            BarsPlugin.setTopInset(b.top);
            return WindowInsetsCompat.CONSUMED;
        });
        ViewCompat.requestApplyInsets(root);
        DriveAuthPlugin.handle(this, getIntent() == null ? null : getIntent().getData());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        DriveAuthPlugin.handle(this, intent == null ? null : intent.getData());
    }
}
''')
print('Projeto Android ajustado (versão %s, versionCode %s)' % (VNAME, VCODE))
