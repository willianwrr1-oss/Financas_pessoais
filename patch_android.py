"""Ajustes no projeto Android gerado pelo Capacitor: permissões, versão, ícones e splash."""
import os, re
from PIL import Image, ImageDraw

RES = 'android/app/src/main/res'
RUN = os.environ.get('RUN', '1')
COR = '#820AD1'

# 1) permissão de alarme exato (concedida na instalação no Android 13+)
p = 'android/app/src/main/AndroidManifest.xml'
s = open(p, encoding='utf-8').read()
if 'USE_EXACT_ALARM' not in s:
    s = s.replace('<uses-permission android:name="android.permission.INTERNET" />',
                  '<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.USE_EXACT_ALARM" />')
    assert 'USE_EXACT_ALARM' in s, 'manifest não alterado'
open(p, 'w', encoding='utf-8').write(s)

# 2) versão (cada compilação tem versionCode maior, para atualizar por cima)
p = 'android/app/build.gradle'
s = open(p, encoding='utf-8').read()
s, n1 = re.subn(r'versionCode \d+', 'versionCode ' + RUN, s)
s, n2 = re.subn(r'versionName "[^"]*"', 'versionName "1.5.' + RUN + '"', s)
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
open(pkg + '/MainActivity.java', 'w', encoding='utf-8').write('''package com.willian.meubolso;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(BackupFolderPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
''')
print('Projeto Android ajustado (versionCode %s)' % RUN)
